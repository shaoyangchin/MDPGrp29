import os
import json
import requests
import bluetooth
from multiprocessing import Process, Queue
from typing import Optional, Any
from dataclasses import dataclass, field
from grid import ObstacleGrid
from parser import parse_android_message
from stm import STMSerialService

@dataclass
class AndroidBluetoothService:
    stm_service: Optional[STMSerialService] = None
    service_name: str = "MDPGRP29-RPI"
    uuid: str = "00001101-0000-1000-8000-00805f9b34fb"
    server_socket: Optional[bluetooth.BluetoothSocket] = field(default=None, init=False)
    client_socket: Optional[bluetooth.BluetoothSocket] = field(default=None, init=False)
    client_info: Optional[Any] = field(default=None, init=False)
    obstacle_grid: ObstacleGrid = field(default_factory=ObstacleGrid, init=False)
    message_queue: Queue = field(default=None)
    
    def initialize_socket(self) -> None:
        """
        Initializes the Bluetooth socket, binds to a port, listens for connections,
        advertises the service, and accepts a client connection.
        """
        try:
            # Make the Bluetooth device discoverable.
            os.system("sudo hciconfig hci0 piscan")
            self.server_socket = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.server_socket.bind(("", bluetooth.PORT_ANY))
            self.server_socket.listen(1)

            port = self.server_socket.getsockname()[1]
            print(f"Waiting on rfcomm{port}")

            bluetooth.advertise_service(
                self.server_socket,
                self.service_name,
                service_id=self.uuid,
                service_classes=[self.uuid, bluetooth.SERIAL_PORT_CLASS],
                profiles=[bluetooth.SERIAL_PORT_PROFILE]
            )

            self.client_socket, self.client_info = self.server_socket.accept()
            print(f"Accepted connection from {self.client_info}")
        except Exception as e:
            if self.server_socket:
                self.server_socket.close()
            raise e

    def receive_message(self) -> str:
        """
        Returns the decoded message as a string.
        Generally used as a helper method to receive messages
        """
        try:
            data = self.client_socket.recv(1024)
            message = data.strip().decode("utf-8")
            print(f"Received from Android: {message}")
            # parse_message(message, self.obstacle_grid, self.stm_service)
            return message
        except OSError as e:
            print(f"Error receiving message from Android: {e}")
            raise e
        except Exception as e:
            print(f"Failed to parse message: {e}")

    def android_receiver(self) -> str:
        """
        Continuously receives messages from the connected Android device 
        and puts it into the message queue.
        """
        while True:
            try:
                msg_str = self.receive_message()
                self.message_queue.put(msg_str)
            except OSError:
                # Exit the loop if the connection is lost.
                print("Android connection dropped")
                self.message_queue.put("ANDROID_DISCONNECTED")
                break
            print("Receiver received:", msg_str)

    def start_receiver_process(self) -> Process:
        """
        Starts the android_receiver method in a separate process.
        Returns the Process object.
        """
        receiver_process = Process(target=self.android_receiver)
        receiver_process.start()
        return receiver_process
        
    def send_message(self, message: str) -> None:
        """
        (Helper method) Sends a message to the connected Bluetooth client.
        """
        print(f"android.py : send_message {message}")
        try:
            if self.client_socket:
                self.client_socket.send(message.encode("utf-8"))
                print(f"Sent message: {message}")
            else:
                print("No client is connected to send the message.")
                raise OSError("No client connection")
        except OSError as e:
            print(f"Error sending message: {e}")
            self.message_queue.put("ANDROID_DISCONNECTED")
            raise e


if __name__ == "__main__":
    # Create an instance of BluetoothService.
    bt_service = AndroidBluetoothService()

    bt_service.initialize_socket()
    receiver_process = bt_service.start_receiver_process()

    # # test the parsing of the messages, 
    # # this is a test case that will work, given from @JR
    # test_messages = [
    #     # Obstacle 1
    #     "ADD, 1, 10, 2",
    #     "FACE, 10, 2, 1",
    #     # Obstacle 2
    #     "ADD, 2, 4, 13",
    #     "FACE, 4, 13, 2",
    #     # send it over to test
    #     "START"
    # ]
    # for msg in test_messages:
    #     parse_message(msg, bt_service.obstacle_grid)
    # bt_service.obstacle_grid.print_grid()
    # print(bt_service.obstacle_grid.to_json())

    receiver_process.join()
