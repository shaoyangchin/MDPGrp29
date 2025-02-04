import serial
import json
import time
import sys
import requests
from picamera2 import Picamera2
from stitch import stitch

import os
import threading
import glob
import logging
import io
import ast

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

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

def capture_send_and_forward_image(picam2, image_folder, flask_server_url):
    """
    Capture an image, send it to the Flask server, and forward the result to STM.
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
                #returns the result based on image recognised
                if class_label == '38':
                    return 'right'
                
                elif class_label == '39':
                    return 'left'
            else:
                logging.error("No class_label found in the response from the Flask server.")
                class_label = "Unknown"
        
        else:
            logging.error(f"Failed to process image on Flask server. Status code: {response.status_code}")
    
    except Exception as e:
        logging.error(f"Error sending image to Flask server: {e}")

def send_command_with_ack(command, usb_serial, timeout=30):
    try:
        usb_serial.write(command.encode('utf-8'))
        #usb_serial.write(f"{command}\n".encode('utf-8'))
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

def task2():
    if isinstance(usb_serial, serial.Serial):
        #Move forward to first block
        send_command_with_ack("a,000,000", usb_serial)
        #take picture of first obstacle
        first_direction = capture_send_and_forward_image(picam2, IMAGE_FOLDER, FLASK_SERVER_BASE_URL)
        logging.info(first_direction)
        if first_direction == 'left':
            #Move forward to second block via left
            send_command_with_ack("c,000,000", usb_serial)
        elif first_direction =='right':
            #Move forward to second block via right
            send_command_with_ack("b,000,000", usb_serial)
        #Tell STM to move back because image is not captured correctly
        else:
            logging.info("Failed to capture image, telling STM to right")
            send_command_with_ack("b,000,000", usb_serial)

        #take picture of second obstacle
        second_direction = capture_send_and_forward_image(picam2, IMAGE_FOLDER, FLASK_SERVER_BASE_URL)
        if second_direction == 'left':
            #Clear second block and return via left
            send_command_with_ack("e,000,000", usb_serial)
        elif second_direction == 'right':
            #Clear second block and return via right
            send_command_with_ack("d,000,000", usb_serial)
        #Tell STM to move back because image is not captured correctly
        else:
            logging.info("Failed to capture image, telling STM to right")
            send_command_with_ack("d,000,000", usb_serial)
        
        logging.info("DONEEE======================================!!!!!!!!!!!")
    
def forward_data(bt_serial, usb_serial):
    
    def read_from_usb():
        
        while True:
            if usb_serial and usb_serial.in_waiting > 0:
                usb_data = usb_serial.read(usb_serial.in_waiting)
                if usb_data:
                       logging.info(f"Received from USB: {usb_data.decode('utf-8', 'ignore')}")
            time.sleep(2)
        

    def read_from_bt():
        while True:
            if bt_serial and bt_serial.in_waiting > 0:
                bt_data = bt_serial.read(bt_serial.in_waiting).decode('utf-8', 'ignore')
                if bt_data:
                    logging.info(f"Bluetooth received: {bt_data}")
                    try:
                        json_data = json.loads(bt_data)
                        process_json(json_data, source='bluetooth')
                    except Exception as e:
                        logging.info(f"Bluetooth Data Error: {e}")    
            time.sleep(0.01)
        
    
    def process_json(data, source):
        #start Task 2 start command 
        if "bfp" in data:
            if source == 'bluetooth':
                task2()
                #Stitch image afterwards
                time.sleep(5)
                stitch()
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


    IMAGE_FOLDER = r"/home/pi/saved_images_Task2"
    os.makedirs(IMAGE_FOLDER, exist_ok=True) 
  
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
            forward_data(bt_serial, usb_serial)
    except KeyboardInterrupt:
        logging.info("Keyboard interrupt received. Shutting down...")
    finally:
        picam2.stop()
        logging.info("Camera stopped.")
