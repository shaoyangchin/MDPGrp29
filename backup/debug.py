import serial
import threading
import time
import glob


def forward_data(usb_serial, ack_flag):
    try:
        def read_from_usb():
            while True:
                if usb_serial and usb_serial.in_waiting > 0:
                    usb_data = usb_serial.read(usb_serial.in_waiting)
                    if usb_data:
                        print(
                            f"USB received: {usb_data.decode('utf-8', 'ignore')}")
                        if b'A' in usb_data:
                            print("Acknowledgment 'A' received from USB.")
                            ack_flag[0] = True
                time.sleep(0.01)

        ack_flag[0] = False
        if usb_serial:
            usb_thread = threading.Thread(target=read_from_usb)
            usb_thread.daemon = True
            usb_thread.start()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if usb_serial:
            usb_serial.close()


def main():
    bluetooth_command = "f,000,000".encode('utf-8')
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
        ack_flag = [False]
        threading.Thread(target=forward_data, args=(
            usb_serial, ack_flag), daemon=True).start()

        while True:
            bt_serial.write(bluetooth_command)
            print("Bluetooth command sent. Waiting for acknowledgment 'A' from USB...")
            while not ack_flag[0]:
                time.sleep(0.1)
            ack_flag[0] = False

            user_input = input("Enter 1 to send command again, 2 to exit: ")
            if user_input == '2':
                break

        if bt_serial.is_open():
            bt_serial.close()
        if usb_serial.is_open():
            usb_serial.close()
        print("Closed all ports. Exiting...")


if __name__ == "__main__":
    main()
