import serial
import time
from dataclasses import dataclass, field
from multiprocessing import Process
from typing import Optional, Callable

from constants import BAUD_RATE, SERIAL_PORT

@dataclass
class STMSerialService:
    serial_port: str = SERIAL_PORT
    baud_rate: int = BAUD_RATE
    serial_link: Optional[serial.Serial] = field(default=None, init=False)
    robot_update_callback: Optional[Callable[[int, int], None]] = field(default=None, init=False)

    def initialize_socket(self) -> None:
        """
        Connects to the STM32 microcontroller using a serial UART connection.
        """
        try:
            self.serial_link = serial.Serial(self.serial_port, self.baud_rate, timeout=1)
            # Optionally, flush buffers.
            self.serial_link.flushInput()
            self.serial_link.flushOutput()
            print(f"Connected to STM32 on {self.serial_port} at {self.baud_rate} baud.")
        except Exception as e:
            print(f"Failed to connect to STM32: {e}")
            self.serial_link = None

    def send_message(self, message: str) -> None:
        """
        Sends a message (utf-8 encoded) to the STM32.
        """
        if self.serial_link:
            try:
                self.serial_link.write(message.encode("utf-8"))
                print(f"Sent to STM32: {message}")
            except Exception as e:
                print(f"Error sending message: {e}")
        else:
            print("Cannot send message; serial link is not connected.")

    def receive_message(self) -> Optional[str]:
        """
        Receives a single message from STM32 (utf-8 decoded).
        """
        if self.serial_link:
            try:
                # Read until newline. Adjust timeout as needed.
                message = self.serial_link.readline().strip().decode("utf-8")
                if message:
                    print(f"Received from STM32: {message}")
                    return message
            except Exception as e:
                print(f"Error receiving message: {e}")
        else:
            print("Cannot receive message; serial link is not connected.")
        return None

    def serial_receiver(self) -> None:
        """
        Continuously receives messages from STM32.
        This method can be run in a separate process.
        """
        print("Starting STM32 serial receiver...")
        while self.serial_link and self.serial_link.is_open:
            message = self.receive_message()
            if message:
                if message.strip() == "FIN":
                    print("Received FIN from STM @@@.")
                else:
                    parts = message.split(",")
                    if parts[0].upper() == "ROBOT" and len(parts) == 3:
                        try:
                            x = int(parts[1].strip())
                            y = int(parts[2].strip())
                            if self.robot_update_callback:
                                self.robot_update_callback(x, y)
                        except ValueError:
                            print("Invalid robot coordinates received.")
                    elif len(parts) == 2:
                        try:
                            x = int(parts[0].strip())
                            y = int(parts[1].strip())
                            if self.robot_update_callback:
                                self.robot_update_callback(x, y)
                        except ValueError:
                            print("Invalid robot coordinates received.")
                    else:
                        print("Received non-coordinate message from STM:", message)
            else:
                time.sleep(0.1)
        print("Serial receiver stopped.")

    def start_receiver_process(self) -> Process:
        """
        Starts the serial_receiver method in a separate process.
        Returns the Process object.
        """
        receiver_process = Process(target=self.serial_receiver)
        receiver_process.start()
        return receiver_process


# Example usage:
if __name__ == "__main__":
    stm_service = STMSerialService()
    stm_service.initialize_socket()
    
    # Start the receiver process to listen for incoming messages.
    receiver_proc = stm_service.start_receiver_process()
    
    # Example: send some commands to the STM32.
    stm_service.send_message("FW05")   # Move forward 5 units
    time.sleep(1)
    stm_service.send_message("STOP")   # Stop all servos
    
    # Let the receiver run for a while.
    time.sleep(5)
    
    stm_service.disconnect()
    receiver_proc.join()
