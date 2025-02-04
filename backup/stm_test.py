from stm import STM  

def main():
    # Initialize the STM communication handler
    stm_device = STM()

    # Connect to the STM32
    stm_device.connect()

    # Example command data
    direction = 'a'   # Direction 
    angle = 0     # Angle in degrees, must be a three-digit integer (045)
    distance = 100    # Distance in units, must be a three-digit integer (100)

    # Send the command to STM32
    stm_device.stm_send_command(direction, angle, distance)

    # Optionally read a response
    response = stm_device.wait_for_message()
    print(f"Response from STM32: {response}")

    # Disconnect from the STM32
    stm_device.disconnect()

if __name__ == "__main__":
    main()