import serial
import socket
import json
import time
import sys
import requests
from picamera2 import Picamera2
import os
import threading
import glob

def test_flask_connection(flask_url):
    """Test the connection to the Flask server using the /status endpoint."""
    url = f"{flask_url}/status"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            json_response = response.json()
            if json_response.get("result") == "ok":
                print("Flask server is reachable and running.")
                return True
            else:
                print(f"Unexpected response: {json_response}")
        else:
            print(f"Flask server responded with status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Failed to connect to Flask server: {e}")
    
    return False

def capture_send_and_forward_image(picam2, image_folder, bt_serial, flask_server_url):
    """
    Capture an image, send it to the Flask server, and forward the result to Android via Bluetooth.
    """
    # Capture image
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    image_path = os.path.join(image_folder, f"image_{timestamp}.jpg")
    
    picam2.capture_file(image_path)
    print(f"Captured image saved at {image_path}")
    
    # Send image to the Flask server
    endpoint = '/predict'  # Flask endpoint for image processing
    try:
        with open(image_path, 'rb') as img_file:
            files = {'file': img_file}
            response = requests.post(flask_server_url + endpoint, files=files)
        
        if response.status_code == 200:
            response_data = response.json()
            print(f"Image processed successfully by Flask server: {response_data}")
            result_data = json.dumps(response_data)
            
            # Forward the result to Android via Bluetooth
            if bt_serial:
                bt_serial.write(result_data.encode('utf-8'))  # Send the result over Bluetooth
                print(f"Forwarded result to Android via Bluetooth: {result_data}")
            else:
                print("Bluetooth connection is not available to forward the result.")
        else:
            print(f"Failed to process image on Flask server. Status code: {response.status_code}")
    
    except Exception as e:
        print(f"Error sending image to Flask server: {e}")


def forward_data(bt_serial, usb_serial, algo_socket_conn, picam2, flask_server_url, image_folder):
    """
    Forwards data between Bluetooth and USB serial and socket for algo, processes JSON data,
    and allows terminal input to be sent to both.
    """
    try:
        def read_from_usb():
            """
            Continuously read data from USB and forward it to Bluetooth
            """
            while True:
                if usb_serial and usb_serial.in_waiting > 0:
                    usb_data = usb_serial.read(usb_serial.in_waiting)
                    if usb_data:
                        print(f"Received from USB: {usb_data.decode('utf-8', 'ignore')}")
                time.sleep(0.01)

        def read_from_bt():
            """
            Continuously read data from Bluetooth, process JSON, and forward to USB
            """
            while True:
                if bt_serial and bt_serial.in_waiting > 0:
                    bt_data = bt_serial.read(bt_serial.in_waiting).decode('utf-8', 'ignore')
                    if bt_data:
                        print(f"Bluetooth received: {bt_data}")
                        try:
                            json_data = json.loads(bt_data)
                            process_json(json_data, source='bluetooth', bt_serial=bt_serial, usb_serial=usb_serial, algo_socket_conn=algo_socket_conn, picam2=picam2, flask_server_url=flask_server_url, image_folder=image_folder)
                        except json.JSONDecodeError:
                            print(f"Received from Android: {bt_data}") 
                time.sleep(0.01)
        
        def read_from_socket():
            while True:
                try:
                    socket_data = algo_socket_conn.recv(1024)
                    if not socket_data:
                        break
                    socket_str = socket_data.decode('utf-8', 'ignore')
                    print(f"Algo Socket received: {socket_str}")
                    try:
                        json_data = json.loads(socket_str)
                        process_json(json_data, source='algo_socket', bt_serial=bt_serial, usb_serial=usb_serial, algo_socket_conn=algo_socket_conn, picam2=picam2, flask_server_url=flask_server_url, image_folder=image_folder)
                    except json.JSONDecodeError:
                        print(f"Received from Algo: {socket_str}") 
    
                except Exception as e:
                    print(f"Socket error: {e}")
                    break

        def process_json(data, source, bt_serial=None, usb_serial=None, algo_socket_conn=None, picam2=None,flask_server_url=None,image_folder=None):
            #Function to handle data sent to multiple sources
            def send_to_connections(send_data,*connections):
                for conn in connections:
                    if conn:
                        if isinstance(conn, serial.Serial):
                            # For USB connections, send data and wait for acknowledgment
                            try:
                                # Send the data
                                conn.write(send_data.encode('utf-8'))
                                print(f"Sent to USB: {send_data}")

                                # Wait for 'A' acknowledgment from the USB
                                ack_received = False
                                while not ack_received:
                                    if conn.in_waiting > 0:
                                        ack = conn.readline().decode('utf-8').strip()  # Read acknowledgment
                                        print(f"Received ACK: {ack}")
                                        if ack == "A":  # Acknowledgment is 'A'
                                            ack_received = True
                                        else:
                                            print(f"Unexpected response: {ack}")
                                    time.sleep(0.1)  # Sleep briefly to avoid overloading the loop

                                print("Command executed successfully after acknowledgment.")

                            except Exception as e:
                                print(f"Error sending data to USB with acknowledgment: {e}")
                        elif isinstance(conn, socket.socket):
                            conn.sendall(send_data.encode('utf-8'))

            #Image ID that is sent from Img Rec --> android
            if "img" in data:
                '''
                Need to implement img rec sending info to algo to link with obstacle ID before sending to android
                '''
                if source == 'algo_socket':
                    capture_send_and_forward_image(picam2, image_folder, bt_serial, flask_server_url)
            #Movement commands that could be from android or algo --> STM
            elif "command" in data:
                if source =='bluetooth' or source =='algo_socket':
                    send_data = ','.join(map(str, data["command"]))
                    send_to_connections(send_data,usb_serial)
            #Obstacle info that is sent from android --> algo 
            elif "obstacle" in data:
                if source == 'bluetooth':
                    send_data = '\n'.join([f"{obstacle_id}:{','.join(map(str, obstacle_data))}" for obstacle_id, obstacle_data in data["obstacle"].items()])
                    send_to_connections(send_data,algo_socket_conn)
            #ASSUMING Robot position that is sent from algo --> android
            elif "robotPosition" in data:
                if source == 'algo_socket':
                    send_data = ','.join(map(str, data["robotPosition"]))
                    send_to_connections(send_data,bt_serial)
            else:
                print("Unknown JSON structure")
                return


        # Start threads for USB-to-Bluetooth and Bluetooth-to-USB forwarding
        if usb_serial:
            usb_thread = threading.Thread(target=read_from_usb)
            usb_thread.daemon = True
            usb_thread.start()

        if bt_serial:
            bt_thread = threading.Thread(target=read_from_bt)
            bt_thread.daemon = True
            bt_thread.start()

        if algo_socket_conn:
            socket_thread = threading.Thread(target=read_from_socket)
            socket_thread.daemon = True
            socket_thread.start()
        
        '''
        # Allow terminal input to send data to both Bluetooth and USB
        while True:
            terminal_input = input("Enter text to send to Bluetooth and USB: ").encode('utf-8')
            if bt_serial:
                bt_serial.write(terminal_input)
            if usb_serial:
                usb_serial.write(terminal_input)
        '''
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if bt_serial:
            bt_serial.close()
        if usb_serial:
            usb_serial.close()
        if algo_socket_conn:
            algo_socket_conn.close()

if __name__ == "__main__":
    # Configure Bluetooth serial (/dev/rfcomm0)
    bt_port = "/dev/rfcomm0"
    bt_baudrate = 9600  # Change as per your Bluetooth device's baudrate

    # Configure USB serial (/dev/ttyUSB0)
    usb_ports = glob.glob("/dev/ttyUSB*")
    usb_port = usb_ports[0] if usb_ports else None
    usb_baudrate = 115200  # Change as per your USB device's baudrate

    # Algo Server configuration
    HOST = '0.0.0.0'  # Listen on all available interfaces
    PORT = 65432      # Port to listen on (non-privileged ports are > 1023)

    # Image Server Configuration
    FLASK_SERVER_BASE_URL = 'http://10.42.0.69:5000'

    # Image folder configuration
    IMAGE_FOLDER = r"/home/pi/saved_images"
    os.makedirs(IMAGE_FOLDER, exist_ok=True) 
  
    bt_serial = None
    usb_serial = None

    #Test whether flask server is able to connect
    test_flask_connection(FLASK_SERVER_BASE_URL)

    # Try to connect to Bluetooth and USB serial
    try:
        bt_serial = serial.Serial(bt_port, bt_baudrate, timeout=1)
        print(f"Connected to Bluetooth on {bt_port}")
    except serial.SerialException as e:
        print(f"Failed to connect to Bluetooth serial: {e}")

    try:
        usb_serial = serial.Serial(usb_port, usb_baudrate, timeout=1)
        print(f"Connected to USB on {usb_port}")
    except serial.SerialException as e:
        print(f"Failed to connect to USB serial: {e}")
    
    # Initialize camera and start it
    #picam2 = Picamera2()
    #picam2.configure(picam2.create_still_configuration())
    #picam2.start()
    conn = None
    picam2=None
    '''
    # Set up socket server
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Server listening on {HOST}:{PORT}")
        
        while True:
            conn, addr = s.accept()
            print(f"Connected by {addr}")
            
            # Start forwarding data
            print("Starting data forwarding between Bluetooth, USB, and Socket...")
            forward_data(bt_serial, usb_serial, conn, picam2, FLASK_SERVER_BASE_URL, IMAGE_FOLDER)
    '''
    forward_data(bt_serial, usb_serial, conn, picam2, FLASK_SERVER_BASE_URL, IMAGE_FOLDER)
    # Stop camera
    #picam2.stop()
    print("Camera stopped.")
