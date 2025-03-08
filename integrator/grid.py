from typing import List, Optional
from constants import Direction

class ObstacleGrid:
    def __init__(self, width: int = 20, height: int = 20):
        self.width = width
        self.height = height
        # Create a grid (list of rows) where each row is a list of cells.
        # (0, 0) will be at the bottom-left.
        self.grid: List[List[Optional[dict]]] = [
            [None for _ in range(width)] for _ in range(height)
        ]
        # Robot position (x, y); initially not set.
        self.robot_position: Optional[tuple] = (0, 0)
        self.robot_direction: Direction = Direction.NORTH

    def clear(self) -> None:
        self.grid: List[List[Optional[dict]]] = [
            [None for _ in range(self.width)] for _ in range(self.height)
        ]
        return None

    def add_obstacle(self, obs_id: str, x: int, y: int) -> None:
        """Add an obstacle with the given ID at coordinate (x, y)."""
        if 0 <= x < self.width and 0 <= y < self.height:
            if self.grid[y][x] is not None:
                print(f"Warning: Cell ({x}, {y}) already occupied. Overwriting.")
            self.grid[y][x] = {"obs_id": obs_id, "face": None}
            print(f"Added obstacle '{obs_id}' at ({x}, {y}).")
        else:
            print("Coordinates out of range for ADD command.")

    def remove_obstacle(self, obs_id: str) -> None:
        """Remove any obstacle with the given ID from the grid."""
        found = False
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if cell is not None and cell.get("obs_id") == obs_id:
                    self.grid[y][x] = None
                    print(f"Removed obstacle '{obs_id}' from ({x}, {y}).")
                    found = True
        if not found:
            print(f"Obstacle '{obs_id}' not found in grid.")

    def update_face(self, x: int, y: int, face: int) -> None:
        """Update the facing direction of an obstacle at (x, y)."""
        self.print_grid()
        if 0 <= x < self.width and 0 <= y < self.height:
            if self.grid[y][x] is None:
                print(f"No obstacle found at ({x}, {y}) to update face.")
            else:
                self.grid[y][x]["face"] = face
                print(f"Updated face of obstacle at ({x}, {y}) to {face}.")
        else:
            print("Coordinates out of range for FACE command.")

    def update_robot_position(self, x: int, y: int, direction: Direction) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.robot_position = (x, y)
            self.robot_direction = direction
            print(f"Robot position updated to: ({x}, {y}) with direction {direction}")
        else:
            print("Robot position out of range.")

    def print_grid(self) -> None:
        """
        Prints the grid with obstacles. If a cell is the robot's location,
        it is marked with "[ R ]". Otherwise, empty cells are "[   ]" and
        occupied cells show "[obs_id:face]".
        """
        print("Obstacle Grid:")
        for y in reversed(range(self.height)):
            line = ""
            for x in range(self.width):
                # If this cell is the robot's location, mark it.
                if self.robot_position is not None and self.robot_position == (x, y):
                    line += "[ R ] "
                else:
                    cell = self.grid[y][x]
                    if cell is None:
                        line += "[   ] "
                    else:
                        obs_id = cell.get("obs_id", "None")
                        face = cell.get("face")
                        face_str = str(face) if face is not None else "None"
                        line += f"[{obs_id}:{face_str}] "
            print(line)

    def find_closest_obstacle_in_direction(self) -> Optional[str]:
        """
        Finds the closest obstacle in the robot's current facing direction.
        The robot's position is (x, y) and the direction is given by self.robot_direction.
        Only obstacles directly in line (i.e., same row for EAST/WEST or same column for NORTH/SOUTH)
        are considered.
        
        Returns:
            The obstacle ID (a string) if found, otherwise None.
        """
        if self.robot_position is None:
            print("Robot position is not set.")
            return None

        rx, ry = self.robot_position
        if self.robot_direction == Direction.NORTH:
            rx += 1
            ry += 1
        elif self.robot_direction == Direction.EAST:
            rx += 1
            ry -= 1
        elif self.robot_direction == Direction.SOUTH:
            rx -= 1
            ry -= 1
        elif self.robot_direction == Direction.WEST:
            rx -=1
            ry += 1

        if self.robot_direction == Direction.NORTH:
            for y in range(ry, self.height):
                cell = self.grid[rx][y]
                if cell is not None:
                    return cell["obs_id"]
        elif self.robot_direction == Direction.EAST:
            for x in range(rx, self.width):
                cell = self.grid[x][ry]
                if cell is not None:
                    return cell["obs_id"]
        elif self.robot_direction == Direction.SOUTH:
            for y in range(ry, -1, -1):
                cell = self.grid[rx][y]
                if cell is not None:
                    return cell["obs_id"]
        elif self.robot_direction == Direction.WEST:
            for x in range(rx, -1, -1):
                cell = self.grid[x][ry]
                if cell is not None:
                    return cell["obs_id"]
        
        # No obstacle found in the direction the robot is facing.
        return ""

    # NOTE: JING RONG SAYS TO USE "Live" not "live"
    def to_json(self, mode: int = 0, server_mode: str = "Live", algo_type: str = "Exhaustive Astar") -> dict:
        """
        Converts the obstacle grid into a JSON-ready dictionary following the schema:
        {
          cat: "obstacles",
          value: {
            obstacles: [
              { id: int, x: int, y: int, d: int },
              ...
            ],
            mode: 0 | 1
          },
          server_mode: "simulator" | "live" | null,
          algo_type: "Exhaustive Astar" | "Euclidean" | "Breadth First Search" | null
        }
        """
        obstacles = []
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if cell is not None:
                    obs_id = cell.get("obs_id", "")
                    try:
                        obs_id_int = int("".join(filter(str.isdigit, obs_id))) if obs_id else None
                    except Exception:
                        obs_id_int = None
                    obstacles.append({
                        "id": obs_id_int,
                        "x": x,
                        "y": y,
                        "d": cell.get("face") if cell.get("face") is not None else 0,
                    })
        json_data = {
            "cat": "obstacles",
            "value": {
                "obstacles": obstacles,
                "mode": mode,
            },
            "server_mode": server_mode,
            "algo_type": algo_type,
        }
        return json_data
