import serial
import time

def listen_bluetooth():
    bluetooth_serial_port = '/dev/rfcomm0'  # Replace with your Bluetooth serial port
    bluetooth_baud_rate = 9600
    
    try:
        bluetooth_serial = serial.Serial(bluetooth_serial_port, bluetooth_baud_rate, timeout=1)
        print(f"Listening on {bluetooth_serial_port}...")

        buffer = ""  # Initialize a buffer to accumulate incoming characters

        while True:
            if bluetooth_serial.in_waiting > 0:
                while bluetooth_serial.in_waiting > 0:
                    char = bluetooth_serial.read().decode('utf-8')
                    buffer += char
                    
                    # Print the current buffer for debugging
                    #print(f"Current buffer: '{buffer}'")
                    
                    # Check if the buffer contains any of the commands
                    if 'close' in buffer:
                        print('Received close command. Closing the port.')
                        break
                    
                    if 'a' in buffer:
                        print('w')
                        # Optionally, you can clear or handle the buffer after processing

                # Break the loop if 'close' command was detected
                if 'close' in buffer:
                    break
                
                # Optionally clear the buffer after processing commands
                buffer = ""
                
    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        if bluetooth_serial.is_open:
            bluetooth_serial.close()
            print("Bluetooth serial connection closed.")

if __name__ == "__main__":
    listen_bluetooth()
