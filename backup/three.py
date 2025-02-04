import serial
import time
import sys
import threading
import glob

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
        
        
        terminal_input = input("Enter text to send to Bluetooth and USB: ").encode('utf-8')

        if bt_serial:
            bt_serial.write(terminal_input)
        if usb_serial:
            usb_serial.write(terminal_input)
        input_allowed = False  # Reset the flag after input
            
        while True:
            

            if not input_allowed:
                print("Waiting for acknowledgment 'A'...")
                ack_received.wait()  # Wait for the 'A' acknowledgment
                ack_received.clear()  # Reset the event for the next iteration
                
            terminal_input = input("Enter text to send to Bluetooth and USB: ").encode('utf-8')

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