import serial 


SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 115200

class STM:

    def __init__(self):
        """
        Initializes the STM communication interface.
        """
        super().__init__()
        self.serial_connection = None
        self.received_messages = []

    def connect(self):
        """Establishes a UART serial connection to the STM32 microcontroller."""
        self.serial_connection = serial.Serial(SERIAL_PORT, BAUD_RATE)
        print("Connected to STM32")

    def disconnect(self):
        """Closes the UART serial connection to the STM32 microcontroller."""
        if self.serial_connection:
            self.serial_connection.close()
            self.serial_connection = None
            print("Disconnected from STM32")

    def send(self, message):
        """Sends a UTF-8 encoded message to the STM32.

        Args:
            message (str): The message to be sent to the STM32.
        """
        if self.serial_connection:
            self.serial_connection.write(message.encode("utf-8"))
            print(f"Sent to STM32: {message.strip()}")

    def wait_for_message(self, timeout=5000):
        """Waits to receive a message from the STM32, decoding it as UTF-8.

        Args:
            timeout (int): The maximum time to wait for a message in milliseconds.

        Returns:
            str: The message received from STM32, or an empty string if no message was received.
        """
        while True:
            if self.serial_connection and self.serial_connection.in_waiting > 0:
                return self.serial_connection.read_all().decode("utf-8")
        return ""
    

    def stm_send_command(self, direction, angle, distance):
        """
        Constructs a command with the specified direction, angle, and distance,
        and sends it to the STM32 microcontroller over UART.

        Args:
            direction (str): The direction character (e.g., 'a', 'b', 'c' for Task 1; 'd', 'e', 'f' for Task 2).
            angle (int): The angle in degrees (should be a 3-digit or 4-digit integer).
            distance (int): The distance (should be a 3-digit or 4-digit integer).
        """
        # Format the data as a comma-separated string
        formatted_data = f"{direction},{angle:03},{distance:03}"

        # Convert the formatted data to a byte string using ASCII encoding
        data_to_send = formatted_data.encode('ascii')

        # Send the formatted data over UART
        if self.serial_connection:
            self.serial_connection.write(data_to_send)
            print(f"Sent to STM32: {formatted_data}")
        else:
            print("Serial connection not established. Cannot send command.")
