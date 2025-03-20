import os
import time
import requests
import multiprocessing
from enum import Enum, auto
from PIL import Image
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple, Optional
from constants import TASK1_MODEL, TASK2_MODEL, SAVE_DIR, OUTPUT_DIR, TASK1_STITCHED_PATH ,RETRY_LIMIT, INVERTED_SYMBOL_MAP, ALGO_POST_PATH, CONFIDENCE_THRESHOLD
from android import AndroidBluetoothService
from stm import STMSerialService
from picamera2 import Picamera2
from ultralytics import YOLO
from constants import Direction
from multiprocessing import Queue
from parser import parse_android_message, parse_stm_message
import numpy as np

class State(Enum):
    IDLE = auto()
    WAITING_FOR_ALGO_RESPONSE = auto()
    WAITING_FOR_STM_TO_MOVE = auto()
    WAITING_FOR_IMAGE_RECOGNITION = auto()
    FINISH = auto()

class Task(Enum):
    WAITING = auto()
    TASK1 = auto()
    TASK2 = auto()

class Task2State(Enum):
    GOING_TO_FIRST_OBSTACLE = auto()
    GOING_TO_SECOND_OBSTACLE = auto()
    FINISH = auto()


@dataclass
class CommunicationManager:
    android_service: AndroidBluetoothService = field(default_factory=AndroidBluetoothService)
    stm_service: STMSerialService = field(default_factory=STMSerialService)
    picam2: Picamera2 = field(init=False)
    android_message_queue: Queue = field(default=None)
    stm_message_queue: Queue = field(default=None)
    state: State = State.IDLE
    algo_path: List[List[Dict[str, Any]]] = field(default=None)
    has_calibrated: bool = False
    current_task: Task = Task.WAITING
    task2_state : Task2State = Task2State.GOING_TO_FIRST_OBSTACLE
    obstacles: List[int] = field(default=None)
    final_positions: List[Tuple[int, int, int]] = field(default=None)

    # list of paths to the pictures
    pictures: List[str] = field(default_factory=list)

    model1: YOLO = field(init=False)
    model2: YOLO = field(init=False)

    def __post_init__(self):
        os.makedirs(SAVE_DIR, exist_ok=True)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        os.makedirs(TASK1_STITCHED_PATH, exist_ok=True)

        self.picam2 = Picamera2()
        self.model1 = YOLO(TASK1_MODEL)
        self.model2 = YOLO(TASK2_MODEL)

        self.picam2.configure(self.picam2.create_still_configuration())
        # Set the STM service's robot update callback to update the obstacle grid.
        self.stm_service.robot_update_callback = self.update_robot_location
        #self.picam2.set_controls({"LensPosition":4.0})     
        self.picam2.start()
        time.sleep(2)
        # Run dummy inference to warm-up the model
        print("Running dummy inference for model warm-up...")
        dummy_frame = np.zeros((416, 416, 3), dtype=np.uint8)  # Create a black dummy frame (416x416 RGB)
        self.model2(dummy_frame, classes=[22, 25])  # Run inference with the dummy frame
        print("Dummy inference complete. Model is ready.")

    def update_robot_location(self, x: int, y: int, direction: Direction) -> None:
        """
        From STM -> RPI
        Callback to update the robot's position on the obstacle grid held by the Android service.
        """
        print(f"Updating robot location to: ({x}, {y}, {direction})")
        self.android_service.obstacle_grid.update_robot_position(x, y, direction)
        self.android_service.send_message(f"ROBOT, {x}, {y}, {direction}")
        print(f"ROBOT, {x}, {y}, {direction}")

    # Calibrate on startup and store calibration state so that we can 
    # handle FIN if calibrated
    def calibrate_stm(self, indoor=True) -> None:
        if indoor:
            self.stm_service.send_message("GC000")
        else:
            self.stm_service.send_message("GC001")
        time.sleep(0.01)
        self.stm_service.send_message("#####")
        time.sleep(5)
        self.has_calibrated = True

    def stm_flower_once(self) -> None:
        """
        This will make the stm rotate 90 degrees
        """
        commands = [
            "BR090",
            "FC075",
            "FR090",
            "FC015",
            "FR090"
        ]

        for command in commands:
            self.stm_service.send_message(command)
            time.sleep(0.1)
        self.stm_service.send_message("#####")

        time.sleep(20)

        # # Wait for the "FIN" response from STM
        # fin_received = False
        # while not fin_received:
        #     response = self.stm_service.receive_message()
        #     if response and response.strip() == "FIN":
        #         fin_received = True
        #     else:
        #         time.sleep(0.1)

        return None

    def task2_first_instruction(self) -> None:
        self.stm_service.send_message("T2100")
        time.sleep(0.01)
        self.stm_service.send_message("#####")
        return None

    def pop_algo_path_to_stm(self) -> None:
        if len(self.algo_path) == 0:
            print("Algo_path is none")
            self.state = State.FINISH
            return None
        commands = self.algo_path.pop(0)
        print(f"pop_algo_path_to_stm : {commands}")
        # Terminating case
        if len(commands) == 1 and commands[0] == "FIN":
            print("Algo_path sent FIN")
            self.stitch_pictures()
            self.state = State.FINISH
            android_service.send_message("FINISH TASK 1")
            return None
        for command in commands:
            print(f"Sending {command}")
            self.stm_service.send_message(command)
            time.sleep(0.01)
        self.stm_service.send_message("#####")
        self.state = State.WAITING_FOR_STM_TO_MOVE

    def extract_snap_positions(self, data):
        result = []
        for cmd in data['commands']:
            if 'SNAP' in cmd['value']:
                pos = cmd['end_position']
                result.append((pos['x'], pos['y'], pos['d']))
        return result

    def process_android_queue(self) -> None:
        """Process messages from the android queue."""
        try:
            while not self.android_message_queue.empty():
                message = self.android_message_queue.get_nowait()
                print(f"Processing from Android Queue: {message}")

                if message == "CALIBRATE0":
                    self.calibrate_stm(indoor=True)
                    continue
                if message == "CALIBRATE1":
                    self.calibrate_stm(indoor=False)
                    continue
                
                # Handle disconnection message from the queue from android
                if message == "ANDROID_DISCONNECTED":
                    print("Android disconnection detected, attempting to reconnect...")
                    self.reconnect_android()
                    continue

                if message == "COMPUTE_TASK1":
                    json_data = self.android_service.obstacle_grid.to_json()
                    print(json_data)
                    self.state = State.WAITING_FOR_ALGO_RESPONSE
                    response = requests.post(ALGO_POST_PATH, json=json_data)
                    from pprint import pprint
                    pprint(response.json())
                    self.algo_path = self.group_commands(response.json())
                    self.obstacles = response.json().get("obstacle_id_list")
                    self.final_positions = self.extract_snap_positions(response.json())
                    print("Grouped commands : ", self.algo_path)
                    print("obstacles : ", self.obstacles)
                    print("final_positions : ", self.final_positions)
                    self.android_service.send_message("FINISHED COMPUTING ALGO")
                    continue
                
                print(123, message)
                # Otherwise, can parse the message
                parse_android_message(message, self.android_service.obstacle_grid, self.stm_service)

                if message == "START1":
                    print("ASKLDJASLKDJ")
                    # Send over the initial batch of commands
                    # json_data = self.test_grid_3()
                    # print("json_data : ", json_data)
                    # response = requests.post(ALGO_POST_PATH, json=json_data)
                    # print("response: ", response)
                    # self.algo_path = self.group_commands(response.json())
                    # self.obstacles = response.json().get("obstacle_id_list")
                    self.pop_algo_path_to_stm()
                    self.current_task = Task.TASK1
                elif message == "START2":
                    # TODO : Tell STM to do something
                    self.task2_first_instruction()
                    self.current_task = Task.TASK2
        except Exception as e:
            # Queue is empty, nothing to do
            return None
        return None

    def process_stm_queue(self) -> None:
        """Process messages from the stm queue."""
        try:
            # Non-blocking check of queue
            while not self.stm_message_queue.empty():
                message = self.stm_message_queue.get_nowait()
                print(f"Processing from STM Queue: {message}")
                if message == "FIN" and self.current_task == Task.TASK1:
                    # We sent over all the algo paths, and we received the FIN from STM
                    # This means that the program has ended
                    # if len(self.algo_path) == 0:
                    #     self.stitch_pictures()
                    #     android_service.send_message("FINISH TASK 1")
                    if not self.has_calibrated:
                        continue

                    latest_position = self.final_positions.pop(0)
                    lx, ly, ld = latest_position
                    if ld == 0:
                        lx += 1
                        ly += 1
                    elif ld == 1:
                        lx += 1
                        ly -= 1
                    elif ld == 2:
                        lx -= 1
                        ly -= 1
                    elif ld == 3:
                        lx -= 1
                        ly += 1
                    self.update_robot_location(lx, ly, ld)

                    # STM moved to the location to take a picture
                    self.state = State.WAITING_FOR_IMAGE_RECOGNITION
                    # snap a picture, and send the BT message out 
                    payload = self.snap()
                    print(f"payload : {payload}")

                    closest_obstacle = self.obstacles.pop(0)
                    if payload[0] != 'NA':
                        # TODO : This should fix the closest obstacle issue, but need to verify
                        # closest_obstacle = android_service.obstacle_grid.find_closest_obstacle_in_direction()
                        android_service.send_message(f"TARGET, {closest_obstacle}, {INVERTED_SYMBOL_MAP[payload[0]]}")
                        # android_service.send_message(f"TARGET, 0, {INVERTED_SYMBOL_MAP[payload[0]]}")
                    else:
                        print("Payload is NA, sending the next batch of commands")
                    # Finished taking picture, send the next batch of commands
                    print("Popping from STM queue")
                    self.pop_algo_path_to_stm()
                    print("Popped from STM queue")
                elif message == "FIN" and self.current_task == Task.TASK2:
                    # Specifically only for task 2, we've sent the first message across
                    # to move the STM to the first obstacle. Now we've received the FIN
                    payload = self.snap2()
                    print(f"payload2 : {payload}")
                    print(777, self.task2_state)
                    if self.task2_state == Task2State.GOING_TO_FIRST_OBSTACLE:
                        print("kl12j3lk12j3kljasd")
                        if payload[0] == 'left': # Left
                            self.stm_service.send_message("T2200")
                            time.sleep(0.1)
                            self.stm_service.send_message("#####")
                        elif payload[0] == 'right': # Right
                            self.stm_service.send_message("T2201")
                            time.sleep(0.1)
                            self.stm_service.send_message("#####")
                        self.task2_state = Task2State.GOING_TO_SECOND_OBSTACLE
                    elif self.task2_state == Task2State.GOING_TO_SECOND_OBSTACLE:
                        if payload[0] == 'left': # Left
                            self.stm_service.send_message("T2300")
                            time.sleep(0.1)
                            self.stm_service.send_message("#####")
                        elif payload[0] == 'right': # Right
                            self.stm_service.send_message("T2301")
                            time.sleep(0.1)
                            self.stm_service.send_message("#####")
                        self.task2_state = Task2State.FINISH
                    else:
                        print("Finish task 2")
                        self.android_service.send_message("FINISH TASK 2")
                        self.current_task = Task.WAITING
                        self.task2_state = Task2State.GOING_TO_FIRST_OBSTACLE
                        self.stitch_pictures() 

                parse_stm_message(message, self.stm_service)
        except Exception as e:
            # Queue is empty, nothing to do
            return None
        return None

    def stitch_pictures(self) -> None:
        """
        Stitch the pictures together from the list of pictures taken in task 1
        """
        # self.pictures = [
        #     "output_20250312_113317.jpg",
        #     "output_20250312_113340.jpg"
        # ] 

        print("In stitch")
        
        padding = 0

        if len(self.pictures) == 0:
            print("No pictures to stitch")
            return None

        images = [Image.open(path) for path in self.pictures]
        max_width = max(img.width for img in images)
        total_height = sum(img.height for img in images) + padding * (len(images) - 1)

        stitched_image = Image.new('RGB', (max_width, total_height), color=(255, 255, 255))
        # Paste each image into the new image
        y_offset = 0
        for img in images:
            # Center the image horizontally if it's narrower than max_width
            x_offset = (max_width - img.width) // 2
            stitched_image.paste(img, (x_offset, y_offset))
            y_offset += img.height + padding

        # Save the final image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_path = f"{TASK1_STITCHED_PATH}/task1_{timestamp}.jpg"
        stitched_image.save(image_path)
        print(f"Stitched image saved to {image_path}")

        # No one needs this
        return None
        
    def test_grid_1(self) -> None:
        self.android_service.obstacle_grid.add_obstacle("1", 1, 16)
        self.android_service.obstacle_grid.add_obstacle("2", 5, 12)
        self.android_service.obstacle_grid.add_obstacle("3", 8, 5)
        self.android_service.obstacle_grid.add_obstacle("4", 11, 14)
        self.android_service.obstacle_grid.add_obstacle("5", 15, 2)
        self.android_service.obstacle_grid.add_obstacle("6", 16, 19)
        self.android_service.obstacle_grid.add_obstacle("7", 19, 9)

        self.android_service.obstacle_grid.update_face(1, 16, 1)
        self.android_service.obstacle_grid.update_face(5, 12, 2)
        self.android_service.obstacle_grid.update_face(8, 5, 0)
        self.android_service.obstacle_grid.update_face(11, 14, 1)
        self.android_service.obstacle_grid.update_face(15, 2, 3)
        self.android_service.obstacle_grid.update_face(16, 19, 2)
        self.android_service.obstacle_grid.update_face(19, 9, 3)
        return self.android_service.obstacle_grid.to_json()

    def test_grid_2(self) -> None:
        self.android_service.obstacle_grid.add_obstacle("1", 2, 18)
        self.android_service.obstacle_grid.update_face(2, 18, 2)
        self.android_service.obstacle_grid.add_obstacle("2", 6, 12)
        self.android_service.obstacle_grid.update_face(6, 12, 0)
        self.android_service.obstacle_grid.add_obstacle("3", 8, 5)
        self.android_service.obstacle_grid.update_face(8, 5, 1)
        self.android_service.obstacle_grid.add_obstacle("4", 16, 1)
        self.android_service.obstacle_grid.update_face(16, 1, 3)
        self.android_service.obstacle_grid.add_obstacle("5", 15, 16)
        self.android_service.obstacle_grid.update_face(15, 16, 2)
        return self.android_service.obstacle_grid.to_json()
        
    def test_grid_3(self) -> None:
        self.android_service.obstacle_grid.add_obstacle("1", 1, 18)
        self.android_service.obstacle_grid.update_face(1, 18, 2)
        self.android_service.obstacle_grid.add_obstacle("2", 16, 15)
        self.android_service.obstacle_grid.update_face(16, 15, 2)
        self.android_service.obstacle_grid.add_obstacle("3", 19, 9)
        self.android_service.obstacle_grid.update_face(19, 9, 3)
        self.android_service.obstacle_grid.add_obstacle("4", 2, 13)
        self.android_service.obstacle_grid.update_face(2, 13, 3)
        self.android_service.obstacle_grid.add_obstacle("5", 10, 7)
        self.android_service.obstacle_grid.update_face(10, 7, 1)
        self.android_service.obstacle_grid.add_obstacle("6", 6, 12)
        self.android_service.obstacle_grid.update_face(6, 12, 0)
        return self.android_service.obstacle_grid.to_json()

    def post_to_algo(self, json_data) -> None:
        response = requests.post(ALGO_POST_PATH, json=json_data)
        self.algo_path = self.group_commands(response.json())
        self.obstacles = response.json().get("obstacle_id_list")
        self.final_positions = self.extract_snap_positions(response.json())
        self.pop_algo_path_to_stm()
        self.current_task = Task.TASK1
        return None

    def start_process(self) -> None:
        """
        Called when the START command is received from the Android Bluetooth service.
        This method:
          1. Converts the obstacle grid into JSON.
          2. Sends it via a POST request to the algorithm endpoint.
          3. Receives a JSON response containing a list of command dictionaries.
          4. Groups the commands into batches (each batch contains commands until a SNAP command is encountered).
          5. Sends each group over the STM serial connection.
        """

        # Calibrate the STM by default
        # self.calibrate_stm(indoor=True)

        # json_data = self.test_grid_3()

        # self.post_to_algo(self.test_grid_3())

        # response = requests.post(ALGO_POST_PATH, json=json_data)
        # from pprint import pprint
        # pprint(response.json())
        # self.algo_path = self.group_commands(response.json())
        # print("Grouped commands : ", self.algo_path)
        # # Send over the initial batch of commands
        # self.pop_algo_path_to_stm()

        # commands = [
        #      "FC050",
        #  ]
        # for command in commands:
        #      self.stm_service.send_message(command)
        #      time.sleep(0.1)
        # self.stm_service.send_message("#####")
        # 
        # return 
        #self.calibrate_stm(indoor=True)
        #time.sleep(10)
        #self.android_message_queue.put("START2")
        while True:
            # Process the message queues.
            self.process_android_queue()
            self.process_stm_queue()

            # Dont hog the CPU
            time.sleep(0.01)

        return

        payload = self.snap()
        closest_obstacle = android_service.obstacle_grid.find_closest_obstacle_in_direction()
        android_service.send_message(f"TARGET, 0, {INVERTED_SYMBOL_MAP[payload[0]]}")
        # android_service.send_message(f"TARGET, {closest_obstacle}, {INVERTED_SYMBOL_MAP[payload[0]]}")
        if self.verify_bullseye(payload):
            # TODO : emit the STM rotating command
            print("VERIFIED BULLSEYE")
            self.calibrate_stm()

            # full 360 rotation
            self.stm_flower_once()
            self.stm_flower_once()
            self.stm_flower_once()
            self.stm_flower_once()

        # self.stm_service.send_message("GCXXX")
        # time.sleep(3)
        # self.stm_service.send_message("G0XXX")

        # 1. Convert the obstacle grid into JSON.
        # obstacles_json = self.android_service.obstacle_grid.to_json()
        # print("Obstacles JSON:")
        # print(json.dumps(obstacles_json, indent=2))

        # # 2. POST the JSON to the algorithm endpoint.
        # try:
        #     response = requests.post(ALGO_POST_PATH, json=obstacles_json)
        #     if response.status_code != 200:
        #         print("Error from algorithm endpoint:", response.status_code)
        #         return

        #     response_json = response.json()
        #     commands = response_json.get("commands", [])
        #     print("Received commands from algorithm:")
        #     print(json.dumps(commands, indent=2))

        #     # 3. Group commands until a SNAP command.
        #     command_groups = self.group_commands(commands)
        #     print("Grouped commands:")
        #     print(json.dumps(command_groups, indent=2))

        #     # 4. For each group, encode and send over STM serial.
        #     for group in command_groups:
        #         group_data = json.dumps(group)
        #         self.stm_service.send_message(group_data)
        #         print("Sent group to STM:", group_data)

        # except Exception as e:
        #     print("Error during POST to algorithm:", e)

    def group_commands(self, commands: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """
        Groups the list of command dictionaries into a list of groups.
        A new group is started whenever a command with a "value" that starts with "SNAP"
        is encountered (the SNAP command itself is not included in the group).

        For example, if the commands list is:
          [cmd1, cmd2, cmd3, SNAP2, cmd4, cmd5, SNAP1, cmd6, FIN]
        then the resulting groups would be:
          [[cmd1, cmd2, cmd3], [cmd4, cmd5], [cmd6, ...]]
        """

        groups = []
        current_group = []

        for cmd in commands.get("commands", []):
            value = cmd.get("value", "")
            if value.startswith("SNAP"):
                # End the current group and start a new one.
                if current_group:
                    groups.append(current_group)
                    current_group = []
            else:
                # current_group.append(cmd)
                current_group.append(value)

        if current_group:
            groups.append(current_group)
        return groups

    def verify_bullseye(self, payload: Tuple[str, str]) -> bool:
        if payload[0] == "Bullseye":
            return True

    # def snap(self) -> Tuple[str, str, str]:
    #     print("Snapping picture 1")
    #     for i in range(RETRY_LIMIT):
    #         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    #         image_path = f"{SAVE_DIR}/image_{timestamp}.jpg"

    #         self.picam2.start()
    #         time.sleep(2)
    #         self.picam2.capture_file(image_path)
    #         # self.picam2.close()

    #         results = self.model1(image_path, classes=[0,1,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30])
    #         detections = []
    #         max_confidence = 0
    #         max_label = None
    #         max_result = None

    #         for result in results:
    #             for box in result.boxes:
    #                 confidence = float(box.conf)
    #                 if confidence > CONFIDENCE_THRESHOLD: 
    #                     label = result.names[int(box.cls)]
    #                     detections.append({"label": label, "confidence": confidence})
    #                     print("Inference : ", label, confidence)

    #                     if confidence > max_confidence:
    #                         max_confidence = confidence
    #                         max_label = label
    #                         max_result = result
            
    #         if max_label is not None:
    #             # Detected left or right
    #             if max_label == "left" or max_label == "right":
    #                 # Use model2 on the same image
    #                 results2 = self.model2(image_path)
    #                 max_confidence2 = 0
    #                 max_label2 = None
    #                 max_result2 = None
                    
    #                 # Get the max of the results
    #                 for result in results2:
    #                     for box in result.boxes:
    #                         confidence = float(box.conf)
    #                         if confidence > CONFIDENCE_THRESHOLD:
    #                             label = result.names[int(box.cls)]
    #                             print("Model2 Inference : ", label, confidence)
                                
    #                             if confidence > max_confidence2:
    #                                 max_confidence2 = confidence
    #                                 max_label2 = label
    #                                 max_result2 = result
                    
    #                 # If model2 found something with confidence above threshold, use their left/right instead
    #                 if max_label2 is not None:
    #                     output_image_path = f"{OUTPUT_DIR}/output_{timestamp}_model2.jpg"
    #                     max_result2.save(output_image_path)
    #                     print(f"✅ Model2 Detected '{max_label2}' with {max_confidence2:.2f} confidence (highest).")
    #                     # Append the picture with bounding boxes from model2
    #                     self.pictures.append(output_image_path)
    #                     return (max_label2, max_confidence2)
    #                 else:
    #                     output_image_path = f"{OUTPUT_DIR}/output_{timestamp}.jpg"
    #                     max_result.save(output_image_path)
    #                     print(f"✅ Detected '{max_label}' with {max_confidence:.2f} confidence (highest).")
    #                     # Append the picture with bounding boxes into it
    #                     self.pictures.append(output_image_path)
    #                     return (max_label, max_confidence)

    #             # Not left or right, just use model 1 
    #             else:
    #                 output_image_path = f"{OUTPUT_DIR}/output_{timestamp}.jpg"
    #                 max_result.save(output_image_path)
    #                 print(f"✅ Detected '{max_label}' with {max_confidence:.2f} confidence (highest).")
    #                 # Append the picture with bounding boxes into it
    #                 self.pictures.append(output_image_path)
    #                 return (max_label, max_confidence)

    #     # Continue, to just go next
    #     print("Returning the default value ('NA', 0) to continue")
    #     # Append the picture that has no bounding boxes into it
    #     self.pictures.append(image_path)
    #     return ('NA', 0)

    def snap(self) -> Tuple[str, str, str]:
        print("Snapping picture 1")
        for i in range(RETRY_LIMIT):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_path = f"{SAVE_DIR}/image_{timestamp}.jpg"

            self.picam2.start()
            time.sleep(2)
            self.picam2.capture_file(image_path)
            # self.picam2.close()

            results = self.model1(image_path, classes=[0,1,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30])
            valid_detections = []
            max_label = None
            max_result = None

            # Process all detections from model1
            for result in results:
                for box in result.boxes:
                    confidence = float(box.conf)
                    if confidence > CONFIDENCE_THRESHOLD: 
                        label = result.names[int(box.cls)]
                        # Get the bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].tolist()  # Box coordinates in (x1, y1, x2, y2) format
                        width = x2 - x1
                        height = y2 - y1
                        area = width * height
                        
                        valid_detections.append({
                            "label": label, 
                            "confidence": confidence,
                            "area": area,
                            "result": result
                        })
                        print("Inference : ", label, confidence, "area:", area)
            
            # If we have valid detections
            if valid_detections:
                # Sort by area - largest first
                valid_detections.sort(key=lambda x: x["area"], reverse=True)
                largest_detection = valid_detections[0]
                max_label = largest_detection["label"]
                max_result = largest_detection["result"]
                max_confidence = largest_detection["confidence"]
                
                # Special handling for left/right detections - try model2
                if max_label == "left" or max_label == "right":
                    # Use model2 on the same image
                    results2 = self.model2(image_path)
                    valid_detections2 = []
                    
                    # Process all detections from model2
                    for result in results2:
                        for box in result.boxes:
                            confidence = float(box.conf)
                            if confidence > CONFIDENCE_THRESHOLD:
                                label = result.names[int(box.cls)]
                                # Get the bounding box coordinates
                                x1, y1, x2, y2 = box.xyxy[0].tolist()
                                width = x2 - x1
                                height = y2 - y1
                                area = width * height
                                
                                valid_detections2.append({
                                    "label": label, 
                                    "confidence": confidence,
                                    "area": area,
                                    "result": result
                                })
                                print("Model2 Inference : ", label, confidence, "area:", area)
                    
                    # If model2 found something with confidence above threshold
                    if valid_detections2:
                        # Sort model2 detections by area - largest first
                        valid_detections2.sort(key=lambda x: x["area"], reverse=True)
                        largest_detection2 = valid_detections2[0]
                        
                        output_image_path = f"{OUTPUT_DIR}/output_{timestamp}_model2.jpg"
                        largest_detection2["result"].save(output_image_path)
                        print(f"✅ Model2 Detected '{largest_detection2['label']}' with {largest_detection2['confidence']:.2f} confidence, area: {largest_detection2['area']:.2f} (largest).")
                        # Append the picture with bounding boxes from model2
                        self.pictures.append(output_image_path)
                        return (largest_detection2["label"], largest_detection2["confidence"])
                    else:
                        output_image_path = f"{OUTPUT_DIR}/output_{timestamp}.jpg"
                        max_result.save(output_image_path)
                        print(f"✅ Detected '{max_label}' with {max_confidence:.2f} confidence, area: {largest_detection['area']:.2f} (largest).")
                        # Append the picture with bounding boxes into it
                        self.pictures.append(output_image_path)
                        return (max_label, max_confidence)
                
                # Not left or right, just use model 1 result
                else:
                    output_image_path = f"{OUTPUT_DIR}/output_{timestamp}.jpg"
                    max_result.save(output_image_path)
                    print(f"✅ Detected '{max_label}' with {max_confidence:.2f} confidence, area: {largest_detection['area']:.2f} (largest).")
                    # Append the picture with bounding boxes into it
                    self.pictures.append(output_image_path)
                    return (max_label, max_confidence)

        # Continue, to just go next if no detection after all retries
        print("Returning the default value ('NA', 0) to continue")
        # Append the picture that has no bounding boxes into it
        self.pictures.append(image_path)
        return ('NA', 0)
    
    
    # This snap is for task 2
    def snap2(self) -> Tuple[str, str]:
        start_time = time.time()
        print("Snapping picture 2")
        output_image_path = ""

        for i in range(RETRY_LIMIT):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_path = f"{SAVE_DIR}/image_{timestamp}.jpg"

            #self.picam2.start()
            #time.sleep(0.5)
            detections = []
            self.picam2.capture_file(image_path)
            results = self.model2(image_path, classes=[22,25])
            for result in results:
                for box in result.boxes:
                    confidence = float(box.conf)
                    if confidence > CONFIDENCE_THRESHOLD: 
                        label = result.names[int(box.cls)]
                        detections.append({"label": label, "confidence": confidence})
                        print("Inference : ", label, confidence)
                        output_image_path = f"{OUTPUT_DIR}/output_{timestamp}.jpg"
                        result.save(output_image_path)
                        # print(f"🖼️ Detection completed! Output saved as {output_image_path}")
                        #print(f"✅ Detected '{label}' with {confidence:.2f} confidence.")
                        end_time = time.time()
                        total_time = end_time - start_time
                        print(f"snap2 time taken: {total_time:.2f} seconds")

            print(f"detections:{detections}")
            if detections:
                print("Returning from colored image")
                max_confidence_detection = max(detections, key=lambda x: x["confidence"])
                max_label = max_confidence_detection["label"]
                max_confidence = max_confidence_detection["confidence"]
                self.pictures.append(output_image_path)
                return (max_label, max_confidence)

            print("No detection, converting to grayscale")
            gray_image_path = f"{SAVE_DIR}/gray_image_{timestamp}.jpg"
            with Image.open(image_path) as img:
                gray_img = img.convert("L")
                gray_img.save(gray_image_path)
            results_gray = self.model2(gray_image_path,classes=[22,25])
            print("hello0")
            for result in results_gray:
                print("hello0.5")
                print(f"result:{result}")
                print(123, result.boxes)
                for box in result.boxes:
                    confidence = float(box.conf)
                    print("hello1")
                    if confidence > CONFIDENCE_THRESHOLD: 
                        print("hello2")
                        label = result.names[int(box.cls)]
                        detections.append({"label": label, "confidence": confidence})
                        print("Inference (grayscale): ", label, confidence)
                        output_image_path = f"{OUTPUT_DIR}/output_gray_{timestamp}.jpg"
                        result.save(output_image_path)
                        # print(f"🖼️ Detection completed! Output saved as {output_image_path}")
                        print(f"✅ Detected '{label}' with {confidence:.2f} confidence. (grayscale)")
                        end_time = time.time()
                        total_time = end_time - start_time
                        print(f"snap2 time taken: {total_time:.2f} seconds")

            if detections:
                print("Returning from grayscale image")
                max_confidence_detection = max(detections, key=lambda x: x["confidence"])
                max_label = max_confidence_detection["label"]
                max_confidence = max_confidence_detection["confidence"]
                self.pictures.append(output_image_path)
                return (max_label, max_confidence)
                
        # Continue, to just go next
        print("Returning the default value (left, 1) to continue")
        return ('left', 1)

    def reconnect_android(self) -> None:
        """
        closes all existing connections
        re-inits all sockets
        restarts the server, so mobile side can (try to) reconnect
        """
        print("Trying to reconnect android bluetooth")
        
        # Close existing connections if they exist
        if self.android_service.client_socket: self.android_service.client_socket.close()
        if self.android_service.server_socket: self.android_service.server_socket.close()
        
        # Reset socket objects
        self.android_service.client_socket = None
        self.android_service.server_socket = None
        self.android_service.client_info = None

        # Reinitialize socket and restart receiver
        try:
            self.android_service.initialize_socket()
            self.android_service_receiver = self.android_service.start_receiver_process()
            print("Successfully reconnected to Android device")
        except Exception as e:
            print(f"Failed to reconnect to Android device: {e}")

# Example usage:
if __name__ == "__main__":

    # Assumption: STM connects before Android
    android_message_queue = Queue()
    stm_message_queue = Queue()

    # Create and connect the services.
    stm_service = STMSerialService(message_queue=stm_message_queue)

    # Connect the STM serial service and start its receiver process.
    stm_service.initialize_socket()
    stm_proc = stm_service.start_receiver_process()

    android_service = AndroidBluetoothService(stm_service=stm_service, message_queue=android_message_queue)
    # Assume the Android Bluetooth service has been initialized and a connection is active.
    android_service.initialize_socket()
    android_service_receiver = android_service.start_receiver_process()

    # Assume these services have been connected elsewhere.
    # For example, AndroidBluetoothService has already accepted a connection,
    # and STMSerialService has opened its serial link.
    # Here, we instantiate the manager with the services.
    manager = CommunicationManager(
        android_service=android_service,
        stm_service=stm_service,
        android_message_queue=android_message_queue,
        stm_message_queue=stm_message_queue
    )

    # When the Bluetooth service sends a "START" command, call start_process().
    # (In your actual application, you might call this from within the Bluetooth receiver.)
    manager.start_process()
