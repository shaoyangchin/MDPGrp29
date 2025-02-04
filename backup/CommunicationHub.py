# stm
import stm_test
from stm import STM
# algo server 
import server_algo
# image recognition rrediction
import client
# android bluetooth connections
import bt
import bt_usb
# image stitching (May remove if not needed)
# import stitch_test

import serial
import time


class CommunicationHub:
    stm_device = None

    def main(self):
        # Initialize the STM communication handler
        stm_device = STM()

        # Connect to the STM32
        stm_device.connect()

        # Example command data
        direction = 'a'   # Direction 
        angle = 45        # Angle in degrees, must be a three-digit integer (045)
        distance = 100    # Distance in units, must be a three-digit integer (100)

        hub.listen_bluetooth()

        # Send the command to STM32
        #stm_device.stm_send_command(direction, angle, distance)

        # Disconnect from the STM32
        stm_device.disconnect()
    
    def handle_received_data(self, data):
        # Dictionary mapping received data to actions
        actions = {
            "fr": ['a',100,0],
            "bk": ['a',-100,0],
            "tl": ['a',0,90],
            "tr": ['a',0,-90],
        }

        action = actions.get(data)
        if action:
            hub.stm_device.stm_send_command(action[0], action[1], action[2])
            print(f"Received '{data}' from Bluetooth. Executed corresponding action.")
        
        # Optionally read a response
        response = hub.stm_device.wait_for_message()
        print(f"Response from STM32: {response}")

    def listen_bluetooth(self):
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
                        
                        # Check for and process complete commands
                        for command in buffer.split():
                            hub.handle_received_data(command)
                    
                        # Clear the buffer after processing commands
                        buffer = ""

                time.sleep(0.1)

        except Exception as e:
            print(f"An error occurred: {e}")

        finally:
            if bluetooth_serial.is_open:
                bluetooth_serial.close()
                print("Bluetooth serial connection closed.")

if __name__ == "__main__":
    hub = CommunicationHub()
    hub.main()
