import serial
import requests
import time
from picamera2 import Picamera2
from PIL import Image
import io
import threading
import glob

# Initialize Picamera2
picam = Picamera2()


def capture_photo():
    picam.start()
    time.sleep(2)  # Allow the camera to adjust
    image = picam.capture_array()
    picam.stop()
    return image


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
            print(result['predictions'][0]['class_name'])
            return result['predictions'][0]['class_name']
        else:
            return None
    else:
        print(f"Error sending image to server: {response.status_code}")
        return None


def forward_data(bt_serial, usb_serial, ack_event):
    try:
        def read_from_usb():
            while True:
                if usb_serial and usb_serial.in_waiting > 0:
                    usb_data = usb_serial.read(usb_serial.in_waiting)
                    if usb_data:
                        print(
                            f"USB received: {usb_data.decode('utf-8', 'ignore')}")
                        if bt_serial:
                            bt_serial.write(usb_data)
                time.sleep(0.01)

        def read_from_bt():
            while True:
                if bt_serial and bt_serial.in_waiting > 0:
                    bt_data = bt_serial.read(bt_serial.in_waiting)
                    if bt_data:
                        print(
                            f"Bluetooth received: {bt_data.decode('utf-8', 'ignore')}")
                        if usb_serial:
                            usb_serial.write(bt_data)

                        if b'A' in bt_data:
                            print("Acknowledgment 'A' received from Bluetooth.")
                            ack_event.set()
                time.sleep(0.01)

        ack_event.clear()
        if usb_serial:
            usb_thread = threading.Thread(target=read_from_usb)
            usb_thread.daemon = True
            usb_thread.start()

        if bt_serial:
            bt_thread = threading.Thread(target=read_from_bt)
            bt_thread.daemon = True
            bt_thread.start()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if bt_serial:
            bt_serial.close()
        if usb_serial:
            usb_serial.close()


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


def main(bluetooth_command, bt_serial, usb_serial):
    ack_event = threading.Event()
    threading.Thread(target=forward_data, args=(
        bt_serial, usb_serial, ack_event), daemon=True).start()

    while True:
        photo = capture_photo()
        image = Image.fromarray(photo)
        stitched_images.append(image)  # add to list to stitch images
        detected_class = send_image_for_inference(image)
        time.sleep(3)  # give time for reading of image

        if detected_class == 'Bullseye':
            print("Bullseye detected, sending Bluetooth command to move...")
            bt_serial.write(bluetooth_command)

            print("Waiting for acknowledgment 'A'...")
            ack_event.wait()
            ack_event.clear()

            time.sleep(2)
        else:
            print("Non-bullseye image detected, stopping...")
            break

    # stitch images
    if stitched_images:
        stitched_result = stitch_images(stitch_images)
        stitched_result.save("stitched_output.jpg")
        print("Stitched image saved as 'stitched_output.jpg'")


if __name__ == "__main__":
    bluetooth_command = "f,000,000"  # Change command here
    bluetooth_command = bluetooth_command.encode(
        'utf-8')  # Encode the command first

    bt_port = "/dev/rfcomm0"
    bt_baudrate = 9600

    usb_ports = glob.glob("/dev/ttyUSB*")
    usb_port = usb_ports[0] if usb_ports else None
    usb_baudrate = 115200

    bt_serial = None
    usb_serial = None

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
