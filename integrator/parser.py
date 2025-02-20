import time
import requests
from grid import ObstacleGrid
from constants import ALGO_POST_PATH
from typing import Optional
from multiprocessing import Process
from stm import STMSerialService

def convert_diff_to_stm(dx: int, dy: int) -> str:
    if dx == -1 and dy == 0:
        return "FC010"
    elif dx == 0 and dy == 1:
        return "FR010"
    elif dx == 1 and dy == 0:
        return "BC010"
    elif dx == 0 and dy == -1:
        return "FL010"

def parse_message(message: str, grid: ObstacleGrid, stm_service: Optional[STMSerialService]):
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

    elif command == "START":
        # Convert the current obstacle grid to JSON.
        json_data = grid.to_json()
        print("START command received. Generated JSON:")
        print(json_data)

        response = requests.post(ALGO_POST_PATH, json=json_data)
        print(response.status_code, response.text)

    elif command == "MOVE":
        if len(tokens) < 3:
            print("Invalid FACE command. Format: MOVE, dx, dy")
            return

        dx = int(tokens[1])
        dy = int(tokens[2])

        if stm_service:
            stm_service.send_message(convert_diff_to_stm(dx, dy))
            time.sleep(2)
            stm_service.send_message("#####")

        return convert_diff_to_stm(dx, dy)

    else:
        print("Unknown command received.")
