import time
import requests
import serial
import glob
import os
from picamera2 import Picamera2
from picamera2.encoders import JpegEncoder
from picamera2.outputs import FileOutput

# Configure USB serial (/dev/ttyUSB0)
usb_ports = glob.glob("/dev/ttyUSB*")
usb_port = usb_ports[0] if usb_ports else None
usb_baudrate = 115200  # Change as per your USB device's baudrate

usb_serial = None

try:
    usb_serial = serial.Serial(usb_port, usb_baudrate, timeout=1)
    print(f"Connected to USB on {usb_port}")
except serial.SerialException as e:
    print(f"Failed to connect to USB serial: {e}")
    usb_serial = None

# Define the image folder to save captured images
IMAGE_FOLDER = "/home/pi/captured_images"  # Change this to your desired folder path
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# Define the Flask server URL
FLASK_SERVER_URL = "http://10.42.0.69:5000/predict"  # Replace with your server's address

def capture_image(image_folder):
    """Capture an image using the Raspberry Pi Camera Module 2 and save it in the specified folder."""
    picam2 = None
    try:
        picam2 = Picamera2()
        picam2.configure(picam2.create_still_configuration())
        picam2.start()
        time.sleep(0.5)  # Camera warm-up time

        # Define the image file path with timestamp to ensure unique filenames
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        image_path = os.path.join(image_folder, f"image_{timestamp}.jpg")

        picam2.capture_file(image_path)
        picam2.stop()
        picam2.close()

        return image_path

    except RuntimeError as e:
        print(f"Error during camera initialization or image capture: {e}")
        if picam2:
            picam2.stop()
            picam2.close()
        return None

def send_image_to_server(image_path):
    """Send the captured image to the Flask server and receive the response."""
    with open(image_path, 'rb') as img_file:
        files = {'file': img_file}
        try:
            response = requests.post(FLASK_SERVER_URL, files=files)
            if response.status_code == 200:
                result = response.json()
                print(f"Received result from server: {result}")
                return result
            else:
                print(f"Error: Server returned status code {response.status_code}")
                return None
        except Exception as e:
            print(f"Error sending image to server: {e}")
            return None

def send_command_to_usb(command):
    if usb_serial:
        usb_serial.write(command.encode('utf-8'))
        print(f"Sent command to USB: {command}")
    else:
        print("USB serial is not connected")

def wait_for_acknowledgement():
    if usb_serial:
        print("Waiting for acknowledgment from USB...")
        while True:
            if usb_serial.in_waiting > 0:
                data = usb_serial.read(usb_serial.in_waiting).decode('utf-8', 'ignore')
                print(f"Received from USB: {data}")
                if 'A' in data:
                    print("Acknowledgment received from USB")
                    return True
            time.sleep(0.1)
    else:
        print("USB serial is not connected")
        return False

def main():
    while True:
        # Step 1: Capture an image and get its file path
        image_path = capture_image(IMAGE_FOLDER)
        if image_path is None or not os.path.exists(image_path):
            print("Failed to capture image")
            continue

        # Step 2: Send image to inference server
        result = send_image_to_server(image_path)
        if result is None:
            print("Failed to get result from inference server")
            continue

        # Process the result
        # The result should contain predictions
        # Each prediction has 'class_name' field
        predictions = result.get('predictions', [])
        bullseye_detected = any(pred.get('class_name') == 'Bullseye' for pred in predictions)

        if bullseye_detected:
            # Step 3: Send command 'f,000,000' to USB
            command = 'f,000,000'
            send_command_to_usb(command)

            # Step 4: Wait for acknowledgment 'A' from USB (without timeout)
            ack_received = wait_for_acknowledgement()
            if not ack_received:
                print("Did not receive acknowledgment from USB")
                continue

            # Step 5: Take another photo and send to inference server
            print("Bullseye detected, command sent, taking another photo")
            continue  # Go back to the beginning of the loop

        else:
            # If image is anything else
            print("I am done. Beep Boop.")
            break  # Exit the loop

if __name__ == '__main__':
    main()
