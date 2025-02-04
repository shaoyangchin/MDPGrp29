import serial
import json
import time
import sys
import requests
from picamera2 import Picamera2
from car2Final import main
from stitch import stitch

import os
import threading
import glob
import logging
import io
import ast

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class SharedState:
    def __init__(self):
        self.obstacle_json = None
        self.lock = threading.Lock()

    def update_obstacle_json(self, new_data):
        with self.lock:
            self.obstacle_json = new_data

    def get_obstacle_json(self):
        with self.lock:
            return self.obstacle_json

# Create an instance of SharedState
shared_state = SharedState()




def test_flask_connection(flask_url):
    """Test the connection to the Flask server using the /status endpoint."""
    url = f"{flask_url}/status"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            json_response = response.json()
            if json_response.get("result") == "ok":
                logging.info("Flask server is reachable and running.")
                return True
            else:
                logging.warning(f"Unexpected response: {json_response}")
        else:
            logging.error(f"Flask server responded with status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to connect to Flask server: {e}")
    
    return False

def capture_send_and_forward_image(picam2, image_folder, bt_serial, flask_server_url, data):
    """
    Capture an image, send it to the Flask server, and forward the result to Android via Bluetooth.
    """
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    image_path = os.path.join(image_folder, f"image_{timestamp}.jpg")
    
    picam2.capture_file(image_path)
    logging.info(f"Captured image saved at {image_path}")
    
    endpoint = '/predict'
    try:
        with open(image_path, 'rb') as img_file:
            files = {'file': img_file}
            response = requests.post(flask_server_url + endpoint, files=files, timeout=10)
        
        if response.status_code == 200:
            response_data = response.json()
            logging.info(f"Image processed successfully by Flask server: {response_data}")

            # Extract the result from the server response
            predictions_list = response_data.get('predictions', {})
            
            if predictions_list:
                class_label = predictions_list.get('class_label')  # Adjust if multiple predictions are returned
                logging.info(f"class_label: {class_label}")
            else:
                class_label = None
            
            if class_label is not None:
                logging.info(f"Result from inference: {class_label}")
            else:
                logging.error("No class_label found in the response from the Flask server.")
                class_label = "Unknown"

            # Build the JSON result in the required format {"img": [first_number, result_value]}
            result_data = {
                'img': [data,class_label]  # The first number (img)  # The second number (result from the server)
            }
            
            # Convert the result data to JSON format
            result_json = json.dumps(result_data)
            
            # Forward the result via Bluetooth if Bluetooth serial is available
            if bt_serial:
                bt_serial.write(result_json.encode('utf-8'))
                logging.info(f"Forwarded result to Android via Bluetooth: {result_json}")
            else:
                logging.warning("Bluetooth connection is not available to forward the result.")
        
        else:
            logging.error(f"Failed to process image on Flask server. Status code: {response.status_code}")
    
    except Exception as e:
        logging.error(f"Error sending image to Flask server: {e}")

def send_command_with_ack(command, usb_serial, timeout=30):
    try:
        usb_serial.write(command.encode('utf-8'))
        logging.info(f"Sent command to STM: {command}")
                
        start_time = time.time()
        while time.time() - start_time < timeout:
            if usb_serial.in_waiting >= 0:
                ack = usb_serial.readline().decode('utf-8').strip()
                #logging.info(f"Received ACK: {ack}")
                if ack == "A" :
                    logging.info("Acknowledgment received from STM: A.")
                    return True
                else:
                    logging.warning(f"Unexpected response: {ack}")
                    
            time.sleep(0.1)

        logging.error("No acknowledgment received within the timeout period.")
        return False
    except Exception as e:
        logging.error(f"Error during communication with STM: {e}")
        return False


def forward_data(bt_serial, usb_serial, picam2, flask_server_url, image_folder):
    """
    Forwards data between Bluetooth and USB serial and calls function for algo, processes JSON data,
    and allows terminal input to be sent to both.
    """
    file_name = "received_commands.txt"
    file_path = os.path.join(TXT_FILE_SAVE_PATH, file_name)
    def read_from_usb():
        
        while True:
            if usb_serial and usb_serial.in_waiting > 0:
                usb_data = usb_serial.read(usb_serial.in_waiting)
                if usb_data:
                       logging.info(f"Received from USB: {usb_data.decode('utf-8', 'ignore')}")
            time.sleep(2.5)
        

    def read_from_bt():
        while True:
            if bt_serial and bt_serial.in_waiting > 0:
                bt_data = bt_serial.read(bt_serial.in_waiting).decode('utf-8', 'ignore')
                if bt_data:
                    logging.info(f"Bluetooth received: {bt_data}")
                    try:
                        json_data = json.loads(bt_data)
                        process_json(json_data, source='bluetooth', bt_serial=bt_serial, usb_serial=usb_serial, 
                                     picam2=picam2, flask_server_url=flask_server_url, image_folder=image_folder)
                    except json.JSONDecodeError:
                        #logging.info("JSONDecodeError, trying to change to dictionary first...")
                        #Full Obstacle List
                        try:
                            obstacle_dict = ast.literal_eval(bt_data)
                            json_string = json.dumps(obstacle_dict)
                            json_data = json.loads(json_string)
                            logging.info(f"Obstacles parsed: {json_data}")
                            process_json(json_data, source='bluetooth', bt_serial=bt_serial, usb_serial=usb_serial, 
                                         picam2=picam2, flask_server_url=flask_server_url, image_folder=image_folder)
                        except (ValueError, SyntaxError) as e:
                            logging.info(f"Bluetooth Obstacle Data Error: {e}")
                        
            time.sleep(0.01)
            
    def process_command_file(file_path, usb_serial):
        with open(file_path, 'r') as file:
            for line_number, line in enumerate(file, 1):
                
                try:
                    json_data = json.loads(line.strip())
                    logging.info(f"Data: {json_data}")
                    if "command" in json_data:
                        command = ','.join(map(str, json_data["command"]))
                        if send_command_with_ack(command, usb_serial):
                            logging.info(f"Line {line_number}: Command '{command}' executed successfully.")
                        else:
                            logging.error(f"Line {line_number}: Failed to execute command '{command}'. Stopping file processing.")
                            break
                    elif "img" in json_data:
                        # Create a new thread for image capture and processing
                        image_thread = threading.Thread(
                            target=capture_send_and_forward_image,
                            args=(picam2, image_folder, bt_serial, flask_server_url, json_data["img"])
                        )
                        image_thread.start()
                        logging.info(f"Line {line_number}: Image capture and processing initiated.")
                        time.sleep(0.2)
                    #sends current robot position to android
                    elif "robotPosition" in json_data:
                        process_json(json_data,source='algo', bt_serial=bt_serial)
                        logging.info(f"Line {line_number}: Updated Robot Position on Android.")
                    else:
                        logging.warning(f"Line {line_number}: Unknown JSON Key: {json_data}")
                
                except json.JSONDecodeError:
                    logging.info(f"Line {line_number}: Invalid JSON or Non-JSON: {line.strip()}")
                except Exception as e:
                    logging.error(f"Line {line_number}: Error processing line: {e}")
                    break
        time.sleep(5)        
        stitch()
    
    def process_json(data, source, bt_serial=None, usb_serial=None, picam2=None, 
                     flask_server_url=None, image_folder=None):
        
        def send_to_connections(send_data, *connections):
            for conn in connections:
                if conn:
                    if isinstance(conn, serial.Serial):
                        if send_command_with_ack(send_data, conn):
                            #logging.info(f"Command '{send_data}' acknowledged by STM.")
                            pass
                        else:
                            logging.error(f"STM failed to acknowledge command '{send_data}'.")
    
        if "command" in data:
            if source == 'bluetooth':
                send_data = ','.join(map(str, data["command"]))
                send_to_connections(send_data, usb_serial)
        elif "be" in data:
            try:
                if source == 'bluetooth':
                    #clear_images(flask_server_url)
                    process_command_file(file_path, usb_serial)
            except:
                logging.info("Command.txt file not present")
        #stores the obstacles
        elif "obstacle" in data:
            if source == 'bluetooth':
                shared_state.update_obstacle_json(data)
        #sends complete list of obstacles
        elif "sendObstacle" in data:
            try:
                logging.info(f"Full Obstacle JSON received from Android: '{data}'")
                obstacle_json = shared_state.get_obstacle_json()
                logging.info(obstacle_json)
                if source == 'bluetooth' and obstacle_json is not None:
                    formatted_obstacle_strings = []
                    obstacles = obstacle_json["obstacle"]
                    sorted_keys = sorted(obstacles.keys(), key=int)
                
                    for key in sorted_keys:
                        x, y, direction = obstacles[key]
                        direction = direction.upper()
                        formatted_obstacle_strings.append(f"{x},{y},{direction}")
                    result = "obstacles " + ";".join(formatted_obstacle_strings)
                    #Calls algo function
                    main(result)
                    logging.info("Sent obstacle list to Algo")
            except:
                logging.info("No obstacle")
        elif "robotPosition" in data:
            if source == 'algo':
                bt_serial.write(data.encode('utf-8'))
        else:
            logging.warning("Unknown JSON structure")
    
    threads = []
    
    if usb_serial:
        usb_thread = threading.Thread(target=read_from_usb)
        usb_thread.daemon = True
        threads.append(usb_thread)
    
    
    if bt_serial:
        bt_thread = threading.Thread(target=read_from_bt)
        bt_thread.daemon = True
        threads.append(bt_thread)

    for thread in threads:
        thread.start()

    try:
        while True:
            terminal_input = input("Enter text to send to Bluetooth and USB: ").encode('utf-8')
            if bt_serial:
                bt_serial.write(terminal_input)
            if usb_serial:
                usb_serial.write(terminal_input)
            
    except KeyboardInterrupt:
        logging.info("Keyboard interrupt received. Shutting down...")
    finally:
        for conn in [bt_serial, usb_serial]:
            if conn:
                conn.close()
        logging.info("All connections closed.")

if __name__ == "__main__":
    bt_port = "/dev/rfcomm0"
    bt_baudrate = 9600

    usb_ports = glob.glob("/dev/ttyUSB*")
    usb_port = usb_ports[0] if usb_ports else None
    usb_baudrate = 115200

    FLASK_SERVER_BASE_URL = 'http://10.42.0.69:5000/'
    #FLASK_SERVER_BASE_URL = 'http://10.42.0.56:5000/'
    #FLASK_SERVER_BASE_URL = 'http://10.42.0.81:5001/'

    IMAGE_FOLDER = r"/home/pi/saved_images"
    os.makedirs(IMAGE_FOLDER, exist_ok=True) 

    TXT_FILE_SAVE_PATH = r"/home/pi/commands"
    os.makedirs(TXT_FILE_SAVE_PATH, exist_ok=True)
  
    bt_serial = None
    usb_serial = None

    
    if not test_flask_connection(FLASK_SERVER_BASE_URL):
        logging.error("Failed to connect to Flask server. Exiting.")
        sys.exit(1)
    
    try:
        bt_serial = serial.Serial(bt_port, bt_baudrate, timeout=1)
        logging.info(f"Connected to Bluetooth on {bt_port}")
    except serial.SerialException as e:
        logging.error(f"Failed to connect to Bluetooth serial: {e}")
    
    try:
        usb_serial = serial.Serial(usb_port, usb_baudrate, timeout=1)
        logging.info(f"Connected to USB on {usb_port}")
    except serial.SerialException as e:
        logging.error(f"Failed to connect to USB serial: {e}")
    
    picam2 = Picamera2()
    picam2.configure(picam2.create_still_configuration(main={"size": (854,640)}))
    picam2.start()

    try:
        while True:
            logging.info("Starting data forwarding between Bluetooth, USB, Algo and Image Rec...")
            forward_data(bt_serial, usb_serial, picam2, FLASK_SERVER_BASE_URL, IMAGE_FOLDER)
    except KeyboardInterrupt:
        logging.info("Keyboard interrupt received. Shutting down...")
    finally:
        picam2.stop()
        logging.info("Camera stopped.")
