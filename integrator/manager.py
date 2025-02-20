import time

from dataclasses import dataclass, field
from typing import List, Dict, Any
from constants import ALGO_POST_PATH
from android import AndroidBluetoothService
from stm import STMSerialService


@dataclass
class CommunicationManager:
    android_service: AndroidBluetoothService = field(default_factory=AndroidBluetoothService)
    stm_service: STMSerialService = field(default_factory=STMSerialService)

    def __post_init__(self):
        # Set the STM service's robot update callback to update the obstacle grid.
        self.stm_service.robot_update_callback = self.update_robot_location

    def update_robot_location(self, x: int, y: int) -> None:
        """
        From STM -> RPI
        Callback to update the robot's position on the obstacle grid held by the Android service.
        """
        print(f"Updating robot location to: ({x}, {y})")
        self.android_service.obstacle_grid.update_robot_position(x, y)

    def start_process(self) -> None:
        """
        Called when the START command is received from the Android Bluetooth service.
        This method:
          1. Converts the obstacle grid into JSON.
          2. Sends it via a POST request to the algorithm endpoint.
          3. Receives a JSON response containing a list of command dictionaries.
          4. Groups the commands into batches (each batch contains commands until a SNAP command is encountered).
          5. Sends each group over the STM serial connection.
        """
        stm_service.send_message("GCXXX")
        time.sleep(3)
        stm_service.send_message("G0XXX")
        # 1. Convert the obstacle grid into JSON.
        # obstacles_json = self.android_service.obstacle_grid.to_json()
        # print("Obstacles JSON:")
        # print(json.dumps(obstacles_json, indent=2))

        # # 2. POST the JSON to the algorithm endpoint.
        # try:
        #     response = requests.post(ALGO_POST_PATH, json=obstacles_json)
        #     if response.status_code != 200:
        #         print("Error from algorithm endpoint:", response.status_code)
        #         return

        #     response_json = response.json()
        #     commands = response_json.get("commands", [])
        #     print("Received commands from algorithm:")
        #     print(json.dumps(commands, indent=2))

        #     # 3. Group commands until a SNAP command.
        #     command_groups = self.group_commands(commands)
        #     print("Grouped commands:")
        #     print(json.dumps(command_groups, indent=2))

        #     # 4. For each group, encode and send over STM serial.
        #     for group in command_groups:
        #         group_data = json.dumps(group)
        #         self.stm_service.send_message(group_data)
        #         print("Sent group to STM:", group_data)

        # except Exception as e:
        #     print("Error during POST to algorithm:", e)

    def group_commands(self, commands: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """
        Groups the list of command dictionaries into a list of groups.
        A new group is started whenever a command with a "value" that starts with "SNAP"
        is encountered (the SNAP command itself is not included in the group).

        For example, if the commands list is:
          [cmd1, cmd2, cmd3, SNAP2, cmd4, cmd5, SNAP1, cmd6, FIN]
        then the resulting groups would be:
          [[cmd1, cmd2, cmd3], [cmd4, cmd5], [cmd6, ...]]
        """
        groups = []
        current_group = []

        for cmd in commands:
            value = cmd.get("value", "")
            if value.startswith("SNAP"):
                # End the current group and start a new one.
                if current_group:
                    groups.append(current_group)
                    current_group = []
                # Optionally, process the SNAP command separately if needed.
            else:
                current_group.append(cmd)

        if current_group:
            groups.append(current_group)
        return groups

# Example usage:
if __name__ == "__main__":
    # Assumption: STM connects before Android

    # Create and connect the services.
    stm_service = STMSerialService()

    # Connect the STM serial service and start its receiver process.
    stm_service.initialize_socket()
    stm_proc = stm_service.start_receiver_process()

    android_service = AndroidBluetoothService(stm_service)
    # Assume the Android Bluetooth service has been initialized and a connection is active.
    android_service.initialize_socket()
    android_service_receiver = android_service.start_receiver_process()

    # Assume these services have been connected elsewhere.
    # For example, AndroidBluetoothService has already accepted a connection,
    # and STMSerialService has opened its serial link.
    # Here, we instantiate the manager with the services.
    manager = CommunicationManager(
        android_service=android_service,
        stm_service=stm_service
    )

    # When the Bluetooth service sends a "START" command, call start_process().
    # (In your actual application, you might call this from within the Bluetooth receiver.)
    manager.start_process()
