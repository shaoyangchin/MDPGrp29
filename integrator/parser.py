import time
import requests
from grid import ObstacleGrid
from constants import ALGO_POST_PATH
from typing import Optional
from multiprocessing import Process
from stm import STMSerialService

def convert_direction_to_stm(direction: int) -> str:
    if direction == 1:
        return "FC100"
    elif direction == 2:
        return "BC100"
    elif direction == 3:
        return "FL180"
    elif direction == 4:
        return "FR180"
    elif direction == 5:
        return "BL180"
    elif direction == 6:
        return "BR180"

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

    elif command == "COMPUTE_TASK1":
        json_data = grid.to_json()
        print("START command received. Generated JSON:")
        print(json_data)
        return json_data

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
        elif parts[0].upper() == "COORD" and len(parts) == 4:
            try:
                bearing_part = parts[1].strip()
                x_part = parts[2].strip()
                y_part = parts[3].strip()
                
                if (bearing_part.startswith("B:") and 
                    x_part.startswith("X:") and 
                    y_part.startswith("Y:")):
                    
                    bearing = int(bearing_part[2:])  # Extract the value after "B:"
                    x = int(x_part[2:])  # Extract the value after "X:"
                    y = int(y_part[2:])  # Extract the value after "Y:"

                    # Convert to grid coordinates
                    x //= 10
                    y //= 10

                    # Currently the x-y is in the bottom of the x, so now we need to convert
                    # to the center of the cell
                    if bearing == 0: # north
                        y += 1
                    elif bearing == 1: # east
                        x += 1
                    elif bearing == 2: # south
                        y -= 1
                    elif bearing == 3: # west
                        x -= 1
                    
                    # Check if values are within expected ranges
                    if 0 <= bearing <= 3 and 0 <= x <= 19 and 0 <= y <= 19:
                        if stm_service.robot_update_callback:
                            stm_service.robot_update_callback(x, y, bearing)
                    else:
                        print("COORD values out of range:", bearing, x, y)
                else:
                    print("Invalid COORD format received:", message)
            except ValueError:
                print("Invalid COORD values received:", message)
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
