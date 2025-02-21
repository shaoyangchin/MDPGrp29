import os
import time
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple
from constants import  MODEL_PATH, SAVE_DIR, OUTPUT_DIR, RETRY_LIMIT, INVERTED_SYMBOL_MAP
from android import AndroidBluetoothService
from stm import STMSerialService
from picamera2 import Picamera2
from ultralytics import YOLO
from constants import Direction
from multiprocessing import Event


@dataclass
class CommunicationManager:
    android_service: AndroidBluetoothService = field(default_factory=AndroidBluetoothService)
    stm_service: STMSerialService = field(default_factory=STMSerialService)
    picam2: Picamera2 = field(init=False)
    model: YOLO = field(init=False)

    def __post_init__(self):
        os.makedirs(SAVE_DIR, exist_ok=True)
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        self.picam2 = Picamera2()
        self.model = YOLO(MODEL_PATH)
        self.picam2.configure(self.picam2.create_still_configuration())
        # Set the STM service's robot update callback to update the obstacle grid.
        self.stm_service.robot_update_callback = self.update_robot_location

    def update_robot_location(self, x: int, y: int, direction: Direction) -> None:
        """
        From STM -> RPI
        Callback to update the robot's position on the obstacle grid held by the Android service.
        """
        print(f"Updating robot location to: ({x}, {y}, {direction})")
        self.android_service.obstacle_grid.update_robot_position(x, y, direction)

    def calibrate_stm(self) -> None:
        self.stm_service.send_message("GCXXX")
        time.sleep(3)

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

        for cmd in commands:
            value = cmd.get("value", "")
            if value.startswith("SNAP"):
                # End the current group and start a new one.
                if current_group:
                    groups.append(current_group)
                    current_group = []
                # Optionally, process the SNAP command separately if needed.
                payload = self.snap()
                android_service.send_message(f"TARGET, {android_service.obstacle_grid.robot_position[0]}, {android_service.obstacle_grid.robot_position[1]}, {payload[0]}")
                if self.verify_bullseye(payload):
                    # TODO : emit the STM rotating command
                    continue
            else:
                current_group.append(cmd)

        if current_group:
            groups.append(current_group)
        return groups

    def verify_bullseye(self, payload: Tuple[str, str]) -> bool:
        if payload[0] == "Bullseye":
            return True

    def snap(self) -> Tuple[str, str]:
        for i in range(RETRY_LIMIT):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_path = f"{SAVE_DIR}/image_{timestamp}.jpg"

            self.picam2.start()
            time.sleep(2)
            self.picam2.capture_file(image_path)
            self.picam2.close()

            results = self.model(image_path)
            detections = []
            for result in results:
                for box in result.boxes:
                    confidence = float(box.conf)
                    if confidence > 0.7: 
                        label = result.names[int(box.cls)]
                        detections.append({"label": label, "confidence": confidence})
                        output_image_path = f"{OUTPUT_DIR}/output_{timestamp}.jpg"
                        result.save(output_image_path)
                        # print(f"🖼️ Detection completed! Output saved as {output_image_path}")
                        print(f"✅ Detected '{label}' with {confidence:.2f} confidence.")
                        return (label, confidence)

# Example usage:
if __name__ == "__main__":
    # Assumption: STM connects before Android

    # Create and connect the services.
    stm_service = STMSerialService()

    # Connect the STM serial service and start its receiver process.
    stm_service.initialize_socket()
    stm_proc = stm_service.start_receiver_process()

    android_service = AndroidBluetoothService(stm_service)
    # Assume the Android Bluetooth service has been initialized and a connection is active.
    android_service.initialize_socket()
    android_service_receiver = android_service.start_receiver_process()

    # Assume these services have been connected elsewhere.
    # For example, AndroidBluetoothService has already accepted a connection,
    # and STMSerialService has opened its serial link.
    # Here, we instantiate the manager with the services.
    manager = CommunicationManager(
        android_service=android_service,
        stm_service=stm_service
    )

    # When the Bluetooth service sends a "START" command, call start_process().
    # (In your actual application, you might call this from within the Bluetooth receiver.)
    manager.start_process()
