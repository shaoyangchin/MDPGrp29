import time
import requests
from grid import ObstacleGrid
from constants import ALGO_POST_PATH
from typing import Optional
from multiprocessing import Process
from stm import STMSerialService

def convert_direction_to_stm(direction: int) -> str:
    if direction == 1:
        return "FC010"
    elif direction == 2:
        return "BC010"
    elif direction == 3:
        return "FL090"
    elif direction == 4:
        return "FR090"
    elif direction == 5:
        return "BL090"
    elif direction == 6:
        return "BR090"

def parse_android_message(message: str, grid: ObstacleGrid, stm_service: Optional[STMSerialService]):
    """
    Parses incoming messages of the forms:
      - MSG, <anything>
      - ADD, obs_id, x, y
      - SUB, obs_id
      - FACE, x, y, dir
      - MOVE, dx, dy
    and updates the obstacle grid accordingly.
    """
    tokens = [token.strip() for token in message.split(",")]
    command = tokens[0].upper()

    if command == "MSG":
        print("MSG:", " ".join(tokens[1:]))

    elif command == "ADD":
        if len(tokens) < 4:
            print("Invalid ADD command. Format: ADD, obs_id, x, y")
            return
        obs_id = tokens[1]
        try:
            x = int(tokens[2])
            y = int(tokens[3])
        except ValueError:
            print("Invalid coordinates provided in ADD command.")
            return
        grid.add_obstacle(obs_id, x, y)

    elif command == "SUB":
        if len(tokens) < 2:
            print("Invalid SUB command. Format: SUB, obs_id")
            return
        obs_id = tokens[1]
        grid.remove_obstacle(obs_id)

    elif command == "FACE":
        if len(tokens) < 4:
            print("Invalid FACE command. Format: FACE, x, y, dir")
            return
        try:
            x = int(tokens[1])
            y = int(tokens[2])
            face = int(tokens[3])
        except ValueError:
            print("Invalid values in FACE command.")
            return
        grid.update_face(x, y, face)

    elif command == "START1" or command == "START2":
        # Convert the current obstacle grid to JSON.
        json_data = grid.to_json()
        print("START command received. Generated JSON:")
        print(json_data)
        return json_data

    elif command == "MOVE":
        if len(tokens) < 2:
            print("Invalid FACE command. Format: MOVE, dx, dy")
            return

        direction = int(tokens[1])

        if stm_service:
            stm_service.send_message(convert_direction_to_stm(direction))
            time.sleep(1)
            stm_service.send_message("#####")

    elif command == "CLEAR":
        grid.clear()
        pass

    else:
        print("Unknown command received.")

def parse_stm_message(message: str, stm_service: STMSerialService):
    if message.strip() == "FIN":
        print("Received FIN from STM @@@.")
    else:
        parts = message.split(",")
        if parts[0].upper() == "ROBOT" and len(parts) == 3:
            try:
                x = int(parts[1].strip())
                y = int(parts[2].strip())
                if stm_service.robot_update_callback:
                     stm_service.robot_update_callback(x, y)
            except ValueError:
                print("Invalid robot coordinates received.")
        elif len(parts) == 2:
            try:
                x = int(parts[0].strip())
                y = int(parts[1].strip())
                if stm_service.robot_update_callback:
                     stm_service.robot_update_callback(x, y)
            except ValueError:
                print("Invalid robot coordinates received.")
        else:
            print("Received non-coordinate message from STM:", message)
    return None