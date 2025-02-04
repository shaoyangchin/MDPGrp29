import serial
import time
import sys
import threading
import glob

def forward_data(bt_serial, usb_serial):
    """
    Forwards data between Bluetooth and USB serial 1:1 and allows terminal input to be sent to both.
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
                        print(f"USB received: {usb_data.decode('utf-8', 'ignore')}")
                        if bt_serial:
                            bt_serial.write(usb_data)
                time.sleep(0.01)

        def read_from_bt():
            """
            Continuously read data from Bluetooth and forward it to USB
            """
            while True:
                if bt_serial and bt_serial.in_waiting > 0:
                    bt_data = bt_serial.read(bt_serial.in_waiting)
                    if bt_data:
                        print(f"Bluetooth received: {bt_data.decode('utf-8', 'ignore')}")
                        if usb_serial:
                            usb_serial.write(bt_data)
                time.sleep(0.01)

        # Start threads for USB-to-Bluetooth and Bluetooth-to-USB forwarding
        if usb_serial:
            usb_thread = threading.Thread(target=read_from_usb)
            usb_thread.daemon = True
            usb_thread.start()

        if bt_serial:
            bt_thread = threading.Thread(target=read_from_bt)
            bt_thread.daemon = True
            bt_thread.start()

        # Allow terminal input to send data to both Bluetooth and USB
        while True:
            terminal_input = input("Enter text to send to Bluetooth and USB: ").encode('utf-8')
            if bt_serial:
                bt_serial.write(terminal_input)
            if usb_serial:
                usb_serial.write(terminal_input)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if bt_serial:
            bt_serial.close()
        if usb_serial:
            usb_serial.close()

if __name__ == "__main__":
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

    # Start forwarding data
    print("Starting data forwarding between Bluetooth and USB...")
    forward_data(bt_serial, usb_serial)

