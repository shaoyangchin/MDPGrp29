import serial
import requests
import time
from picamera2 import Picamera2
from PIL import Image
import io
import sys
import threading
import glob

# Initialize Picamera2
picam = Picamera2()

# Bluetooth and USB serial forwarding
def forward_data(bt_serial, usb_serial):
    """
    Forwards data between Bluetooth and USB serial 1:1 and allows terminal input to be sent to both.
    Waits for acknowledgment 'A' before allowing new input.
    """
    input_allowed = False  # Flag to control input prompting
    ack_received = threading.Event()  # Event to signal when 'A' is received

    try:
        def read_from_serial(serial_port, port_name):
            """
            Continuously read data from the specified serial port and forward it to the other port
            """
            nonlocal input_allowed
            while True:
                if serial_port and serial_port.in_waiting > 0:
                    data = serial_port.read(serial_port.in_waiting)
                    if data:
                        print(f"{port_name} received: {data.decode('utf-8', 'ignore')}")
                        if port_name == "USB" and bt_serial:
                            bt_serial.write(data)
                        elif port_name == "Bluetooth" and usb_serial:
                            usb_serial.write(data)

                        # Check for acknowledgment
                        if b'A' in data:
                            print(f"Acknowledgment 'A' received from {port_name}")
                            input_allowed = True
                            ack_received.set()  # Signal that 'A' has been received

                time.sleep(0.01)

        # Start threads for USB-to-Bluetooth and Bluetooth-to-USB forwarding
        if usb_serial:
            usb_thread = threading.Thread(target=read_from_serial, args=(usb_serial, "USB"))
            usb_thread.daemon = True
            usb_thread.start()

        if bt_serial:
            bt_thread = threading.Thread(target=read_from_serial, args=(bt_serial, "Bluetooth"))
            bt_thread.daemon = True
            bt_thread.start()

        # Allow terminal input to send data to both Bluetooth and USB
        
        
        while True:
            terminal_input = input("Enter text to send to Bluetooth and USB: ").encode('utf-8')


            if not input_allowed:
                print("Waiting for acknowledgment 'A'...")
                ack_received.wait()  # Wait for the 'A' acknowledgment
                ack_received.clear()  # Reset the event for the next iteration
                

            if bt_serial:
                bt_serial.write(terminal_input)
            if usb_serial:
                usb_serial.write(terminal_input)
            input_allowed = False  # Reset the flag after input

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if bt_serial:
            bt_serial.close()
        if usb_serial:
            usb_serial.close()

# Helper function to capture photo
def capture_photo():
    picam.start()
    time.sleep(2)  # Allow the camera to adjust
    image = picam.capture_array()
    picam.stop()
    return image

# Send image to the inference server
def send_image_for_inference(image):
    url = "http://10.42.0.69:5000/predict"  # Replace with actual URL

    # Ensure the image is in RGB mode before saving as JPEG
    if image.mode == 'RGBA':
        image = image.convert('RGB')

    image_bytes = io.BytesIO()
    image.save(image_bytes, format='JPEG')
    image_bytes.seek(0)

    files = {'file': image_bytes}
    response = requests.post(url, files=files)

    if response.status_code == 200:
        result = response.json()  # Assuming response is JSON format
        
        # Check the predictions and return the class_name of the first prediction
        if result['predictions']:
            return result['predictions'][0]['class_name']
        else:
            return None
    else:
        print(f"Error sending image to server: {response.status_code}")
        return None

# Main logic
def main(bluetooth_command, bt_serial, usb_serial):
    stitched_images = []
    block_faces = ['face1', 'face2', 'face3', 'face4']
    ack_event = threading.Event()  # Event to signal acknowledgment

    # Start forwarding data in a separate thread
    threading.Thread(target=forward_data, args=(bt_serial, usb_serial), daemon=True).start()

    for face in block_faces:
        # Capture the current face
        print(f"Capturing photo for {face}...")
        photo = capture_photo()
        image = Image.fromarray(photo)
        stitched_images.append(image)  # Add to list for later stitching

        # Send photo to inference server
        detected_class = send_image_for_inference(image)
        
        if detected_class == 'bullseye':
            print(f"Bullseye detected on {face}, sending Bluetooth command...")
            
            # Send the Bluetooth command as input to serial
            command_to_send = f"{bluetooth_command}\n"  # Add newline for proper command termination
            if bt_serial:
                bt_serial.write(command_to_send.encode())
                print(f"Sent command: {bluetooth_command}")
            else:
                print("Error: Bluetooth serial not available")

            # Wait for acknowledgment 'A' before taking another photo
            print("Waiting for acknowledgment 'A'...")
            ack_event.clear()  # Ensure the event is cleared before waiting
            ack_event.wait()  # Wait for the acknowledgment
            print("Acknowledgment 'A' received. Moving to next face.")
            
            time.sleep(2)  # Wait for car to rotate before next capture
        else:
            print(f"Non-bullseye face detected on {face}, stopping...")
            break

    # Stitch all photos together
    stitched_result = stitch_images(stitched_images)
    stitched_result.save("stitched_output.jpg")
    print("Stitched image saved. Program stopped.")

# Function to stitch images (basic horizontal stitching example)
def stitch_images(images):
    widths, heights = zip(*(i.size for i in images))
    total_width = sum(widths)
    max_height = max(heights)

    stitched_image = Image.new('RGB', (total_width, max_height))

    x_offset = 0
    for img in images:
        stitched_image.paste(img, (x_offset, 0))
        x_offset += img.size[0]

    return stitched_image

if __name__ == "__main__":
    # Input Bluetooth command for the car to move to the next face
    bluetooth_command = "f,000,000"  # Example command, can be customized

    # Configure Bluetooth serial (/dev/rfcomm0)
    bt_port = "/dev/rfcomm0"
    bt_baudrate = 9600  # Change as per your Bluetooth device's baudrate

    # Configure USB serial (/dev/ttyUSB0)
    usb_ports = glob.glob("/dev/ttyUSB*")
    usb_port = usb_ports[0] if usb_ports else None
    usb_baudrate = 115200  # Change as per your USB device's baudrate

    bt_serial = None
    usb_serial = None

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

    if bt_serial and usb_serial:
        print("Starting data forwarding between Bluetooth and USB...")
        main(bluetooth_command, bt_serial, usb_serial)
