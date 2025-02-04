import serial
import time

def read_bluetooth(bt_serial):
    """
    Continuously read data from Bluetooth serial and print it
    """
    try:
        while True:
            if bt_serial.in_waiting > 0:
                bt_data = bt_serial.read(bt_serial.in_waiting)
                if bt_data:
                    print(f"Bluetooth received: {bt_data.decode('utf-8', 'ignore')}")
            time.sleep(0.1)
    except Exception as e:
        print(f"Error: {e}")
    finally:
        bt_serial.close()

if __name__ == "__main__":
    # Configure Bluetooth serial (/dev/rfcomm0)
    bt_port = "/dev/rfcomm0"  # Change to your actual Bluetooth serial port
    bt_baudrate = 9600  # Adjust according to your Bluetooth module's settings

    try:
        bt_serial = serial.Serial(bt_port, bt_baudrate, timeout=1)
        print("Listening to Bluetooth serial...")
        read_bluetooth(bt_serial)

    except serial.SerialException as e:
        print(f"Failed to connect to Bluetooth serial: {e}")
