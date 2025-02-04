import serial
import time

def handle_received_data(data, usb_serial):
    # Dictionary mapping received data to actions
    actions = {
        "f": lambda: usb_serial.write(b'move forward\n'),
        "d": lambda: usb_serial.write(b'move backward\n'),
        "tl": lambda: usb_serial.write(b'turn left\n'),
        "tr": lambda: usb_serial.write(b'turn right\n'),
    }

    action = actions.get(data)
    if action:
        action()
        print(f"Received '{data}' from Bluetooth. Executed corresponding action.")

def main():
    # Set up Bluetooth serial communication
    bluetooth_serial_port = '/dev/rfcomm0'  # Bluetooth serial port
    bluetooth_baud_rate = 9600
    bluetooth_serial = serial.Serial(bluetooth_serial_port, bluetooth_baud_rate, timeout=1)

    # Set up USB serial communication
    usb_serial_port = '/dev/ttyUSB0'  # USB serial port
    usb_baud_rate = 9600
    usb_serial = serial.Serial(usb_serial_port, usb_baud_rate, timeout=1)

    print("Waiting for Bluetooth signal...")

    buffer = ""  # Initialize a buffer to accumulate incoming characters

    try:
        while True:
            # Read from the Bluetooth serial port
            if bluetooth_serial.in_waiting > 0:
                while bluetooth_serial.in_waiting > 0:
                    char = bluetooth_serial.read().decode('utf-8')
                    buffer += char

                    # Print buffer for debugging
                    print(f"Current buffer: '{buffer}'")

                    # Process the buffer
                    if 'close' in buffer:
                        print('Received close command. Closing the ports.')
                        raise SystemExit  # Exit the loop and close the ports
                    
                    # Check for and process complete commands
                    for command in buffer.split():
                        handle_received_data(command, usb_serial)
                    
                    # Clear the buffer after processing commands
                    buffer = ""

            time.sleep(0.1)

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        if bluetooth_serial.is_open:
            bluetooth_serial.close()
        if usb_serial.is_open:
            usb_serial.close()
        print("Serial connections closed.")

if __name__ == "__main__":
    main()
