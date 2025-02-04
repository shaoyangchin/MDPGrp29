import json
import math
import time
from itertools import permutations
from collections import deque
from typing import List, Tuple
import rsplan as rs
from utils import Position, Obstacle, Direction, Goal, from_rs_pose, to_rs_pose

TURNING_RADIUS = 22.5
OBSTACLE_CLEARANCE = 35
GOAL_OBSTACLE_OFFSET = 50


def does_line_intersect_square(
    start: Tuple[float, float],
    end: Tuple[float, float],
    square_center: Tuple[float, float],
    size: float,
) -> bool:
    """
    Check if a line segment intersects with a square.
    """
    half_size = size / 2

    # Define the corners of the square
    square_corners = [
        (square_center[0] - half_size, square_center[1] - half_size),  # Bottom left
        (square_center[0] + half_size, square_center[1] - half_size),  # Bottom right
        (square_center[0] + half_size, square_center[1] + half_size),  # Top right
        (square_center[0] - half_size, square_center[1] + half_size),  # Top left
    ]

    # Check if the line segment intersects any of the square's sides
    for i in range(4):
        square_start = square_corners[i]
        square_end = square_corners[(i + 1) % 4]  # Wrap around to the first corner

        if do_lines_intersect(start, end, square_start, square_end):
            return True

    return False


def do_lines_intersect(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    q1: Tuple[float, float],
    q2: Tuple[float, float],
) -> bool:
    """
    Check if two line segments intersect.
    """

    def orientation(
        p: Tuple[float, float], q: Tuple[float, float], r: Tuple[float, float]
    ) -> int:
        """Return orientation of the ordered triplet (p, q, r).
        0 -> p, q and r are collinear
        1 -> Clockwise
        2 -> Counterclockwise
        """
        val = (q[1] - p[1]) * (r[0] - q[0]) - (q[0] - p[0]) * (r[1] - q[1])
        if val == 0:
            return 0  # collinear
        return 1 if val > 0 else 2  # clock or counterclock wise

    o1 = orientation(p1, p2, q1)
    o2 = orientation(p1, p2, q2)
    o3 = orientation(q1, q2, p1)
    o4 = orientation(q1, q2, p2)

    # General case
    if o1 != o2 and o3 != o4:
        return True

    # Special Cases (collinear cases)
    return False


def is_point_in_square(
    point: Tuple[float, float], square_center: Tuple[float, float], size: float
) -> bool:
    """
    Check if a point is inside a square.
    """
    half_size = size / 2
    x, y = point
    x1, y1 = square_center
    return (x1 - half_size <= x <= x1 + half_size) and (
        y1 - half_size <= y <= y1 + half_size
    )


def path_collide_with_obstacles(
    path_rs: rs.Path, obstacles: List[Obstacle]
) -> None | Obstacle:
    """
    Check if a Reeds-Shepp path collides with any obstacles.
    """
    for obstacle in obstacles:
        if is_obstacle_in_reeds_shepp_path(path_rs, obstacle):
            return obstacle
    return False


def is_obstacle_in_reeds_shepp_path(
    path_rs: rs.Path, obstacle: Obstacle
) -> None | Obstacle:
    """
    Check if an obstacle intersects with a Reeds-Shepp path.
    """
    # Generate the Reeds-Shepp path
    # path_rs = rsplan.path(start_pose, end_pose, turn_radius, runway_length, step_size)

    # Get the waypoints from the generated path
    waypoints = path_rs.waypoints()

    # Check each segment of the path for intersections with obstacles
    for waypoint in waypoints:
        if is_point_in_square(
            (waypoint.x, waypoint.y),
            (obstacle.x, obstacle.y),
            obstacle.width + 35,
        ):
            return obstacle

    return False  # No obstacles detected in the way


def set_goal(obstacle: Obstacle) -> Goal:
    """
    Set a goal position based on the obstacle's position and direction.
    """
    direction = obstacle.direction
    x, y = obstacle.x, obstacle.y

    offsets = {
        Direction.N: (0, GOAL_OBSTACLE_OFFSET, Direction.S.value),
        Direction.S: (0, -GOAL_OBSTACLE_OFFSET, Direction.N.value),
        Direction.E: (GOAL_OBSTACLE_OFFSET, 0, Direction.W.value),
        Direction.W: (-GOAL_OBSTACLE_OFFSET, 0, Direction.E.value),
    }

    if direction not in offsets:
        raise ValueError("Invalid direction")

    dx, dy, new_dir = offsets[direction]
    new_x, new_y = x + dx, y + dy

    return Goal(new_x, new_y, new_dir, obstacle)


def heuristic(a: Position, b: Position):
    """
    Calculate the Manhattan distance between two positions.
    """
    return abs(a.x - b.x) + abs(a.y - b.y)


def nearest_neighbor_tsp(start: Position, goals: List[Position]) -> List[Position]:
    """
    Solve the Traveling Salesman Problem (TSP) using the Nearest Neighbor heuristic.
    """
    order = [start]
    current = start
    remaining_goals = goals.copy()
    while remaining_goals:
        next_goal = min(remaining_goals, key=lambda g: heuristic(current, g))
        remaining_goals.remove(next_goal)
        order.append(next_goal)
        current = next_goal
    return order


def sort_goals_by_distance(start: Position, goals: List[Position]) -> List[Position]:
    """
    Sort the goals by their distance from the start position.
    """
    return sorted(goals, key=lambda g: heuristic(start, g))


def sort_obstacles_by_distance(
    start: Position, obstacles: List[Obstacle]
) -> List[Obstacle]:
    """
    Sort the obstacles by their distance from the start position.
    """
    return sorted(obstacles, key=lambda o: heuristic(start, Position(o.x, o.y, 0)))


def avoid_obstacle(
    start: Position,
    end: Position,
    obstacle: Obstacle,
    path: rs.Path,
    offset=30,
) -> rs.Path:
    # Proceed with normal obstacle avoidance if the car isn't too close
    if is_obstacle_in_reeds_shepp_path(path, obstacle):
        # Determine the position to place new goals based on the obstacle
        if start.x - obstacle.x > 0:  # Moving left of the obstacle
            x = obstacle.x + offset  # Place goal to the right of the obstacle
        elif start.x - obstacle.x < 0:  # Moving right of the obstacle
            x = obstacle.x - offset  # Place goal to the left of the obstacle
        else:  # Moving vertically
            x = obstacle.x + offset if obstacle.x + offset < 20 else obstacle.x - offset

        if start.y - obstacle.y > 0:  # Moving above the obstacle
            y = obstacle.y + offset  # Place goal below the obstacle
        elif start.y - obstacle.y < 0:  # Moving below the obstacle
            y = obstacle.y - offset  # Place goal above the obstacle
        else:  # Moving horizontally
            y = obstacle.y + offset if obstacle.y + offset < 20 else obstacle.y - offset
    return rs.path(to_rs_pose(start), to_rs_pose(end), TURNING_RADIUS, 0, 1)


def avoid_obstacles(
    start: Position,
    obstacle: Obstacle,
    goals: List[Position],
    path: rs.Path,
    min_distance=20,
):
    """
    Avoids obstacles while generating goals by ensuring no nearby obstacle is
    falsely considered in the path. Ignores obstacles within a minimum distance.

    Parameters:
    start (Position): Starting point of the car.
    obstacle (Obstacle): The obstacle to avoid.
    goals (List[Position]): The list of goal points.
    path (Path): The path object to check for collisions.
    min_distance (float): Minimum distance to ignore nearby obstacles.

    Returns:
    list: Updated list of goals avoiding the obstacle.
    """
    # Check if the car is too close to the obstacle, if so, ignore it for this path
    car_x, car_y = start.x, start.y
    obstacle_x, obstacle_y = obstacle.x, obstacle.y

    distance_to_obstacle = math.sqrt(
        (car_x - obstacle_x) ** 2 + (car_y - obstacle_y) ** 2
    )

    if distance_to_obstacle <= min_distance:
        print(
            f"Ignoring obstacle {obstacle.index} as it is within the minimum distance."
        )
        return goals  # Skip this obstacle since it's too close

    # Proceed with normal obstacle avoidance if the car isn't too close
    if is_obstacle_in_reeds_shepp_path(path, obstacle):
        # Determine the position to place new goals based on the obstacle
        if start.x - obstacle.x > 0:  # Moving left of the obstacle
            x = obstacle.x + 30  # Place goal to the right of the obstacle
        elif start.x - obstacle.x < 0:  # Moving right of the obstacle
            x = obstacle.x - 30  # Place goal to the left of the obstacle
        else:  # Moving vertically
            x = obstacle.x + 30 if obstacle.x + 30 < 20 else obstacle.x - 30

        if start.y - obstacle.y > 0:  # Moving above the obstacle
            y = obstacle.y + 30  # Place goal below the obstacle
        elif start.y - obstacle.y < 0:  # Moving below the obstacle
            y = obstacle.y - 30  # Place goal above the obstacle
        else:  # Moving horizontally
            y = obstacle.y + 30 if obstacle.y + 30 < 20 else obstacle.y - 30

        # Find the index of the current goal in the goals list
        goal_index = None
        for index, goal in enumerate(goals):
            if goal == set_goal(obstacle):  # Assuming set_goal returns a goal tuple
                goal_index = index
                break

        # Append the new goals just after the found goal
        if goal_index is not None:
            goals.insert(
                goal_index + 1, (x, obstacle.y, math.pi / 2)
            )  # Goal to the side of the obstacle
            goals.insert(
                goal_index + 2, (obstacle.x, y, 0)
            )  # Goal above/below the obstacle

    return goals


def convert_segments_to_commands(path_segments, command_list, obstacle_id=None):
    """
    Convert the path segments to commands for the car to follow.
    """
    for segment in path_segments:
        seg_type = segment.type  # e.g., 'left', 'straight', 'right'
        direction = segment.direction  # e.g., 1 or -1
        # Length of the segment

        # Determine command based on segment type and direction
        if seg_type == "left":
            length = segment.length
            command = "u" if direction == 1 else "x"
        elif seg_type == "straight":
            length = segment.length
            command = "v" if direction == 1 else "y"
        elif seg_type == "right":
            length = segment.length
            command = "w" if direction == 1 else "z"
        else:
            continue  # Skip unknown segment types

        # Append the command and length to the commands list
        command_list.append(f"{command}, {length:.3f}")

    # Append the img command with the obstacle ID
    if obstacle_id is not None:
        command_list.append(f"img, {obstacle_id}")  # Include obstacle ID in img command
    else:
        command_list.append("img")  # Just append img if no obstacle found

    return command_list


def convert_commands_to_json(commands):
    """
    Convert the list of commands to a list of JSON dictionaries.
    """
    json_commands = []

    for command in commands:
        if command.startswith("img"):
            # Create a JSON entry for the img command with the obstacle ID
            if len(command.split(", ")) > 1:
                obstacle_id = command.split(", ")[1]
                command_dict = {
                    "img": int(obstacle_id)  # Use int to ensure the ID is a number
                }
            else:
                command_dict = {"img": None}  # or some other logic if no ID is present
        else:
            cmd, length_str = command.split(", ")  # Assume valid command format
            length = abs(
                float(length_str)
            )  # Convert to float and take the absolute value

            # Split into integer and decimal parts
            integer_part = int(length)
            decimal_part = int(
                (length - integer_part) * 1000
            )  # Convert to integer for 3 decimal places

            # Format the integer part with leading zeros (3 digits) and the decimal part (3 digits)
            formatted_integer = f"{integer_part:03}"  # Ensure 3 digits
            formatted_decimal = f"{decimal_part:03}"  # Ensure 3 digits

            # Create the dictionary for the command
            command_dict = {"command": [cmd, formatted_integer, formatted_decimal]}

        # Append the dictionary to the list
        json_commands.append(command_dict)

    return json_commands


def parse_obstacles(obstacles_str) -> List[Obstacle]:
    """
    Parse the obstacles string and return a list of Obstacle objects.
    """
    obstacles = []
    for idx, obs in enumerate(obstacles_str.split(";"), 1):  # Start IDs from 1
        x_str, y_str, direction_str = obs.split(",")
        direction = Direction[direction_str]
        x = float(10 * int(x_str) + 5)
        y = float(190 - 10 * int(y_str) + 5)
        obstacle = Obstacle(x, y, direction, idx)
        obstacles.append(obstacle)  # Include obstacle ID
    return obstacles


def generate_goal_sequence_permutations(goals: List[Position]) -> List[List[Position]]:
    """
    Generate all possible permutations of the goal sequence.
    """
    goal_permutations = list(permutations(goals))
    return goal_permutations


def find_shortest_path_from_remaining_goals_dfs(
    start: Position, goals: List[Position], obstacles: List[Obstacle]
):
    """
    Find the shortest path from the remaining goals.
    """
    memo = {}
    deadends = find_path_deadends(goals, obstacles)

    def dfs(
        current_position: Position,
        remaining_goals: List[Position],
        current_path: List[rs.Path],
        memo: dict,
        deadends: set,
    ) -> List[rs.Path]:
        if not remaining_goals:
            return current_path

        # Create a unique key for the current state
        state_key = (current_position, tuple(remaining_goals))
        if state_key in memo:
            return memo[state_key]
        if state_key in deadends:
            return []

        shortest_path: List[rs.Path] = []
        for i, goal in enumerate(remaining_goals):
            if (start, goal) in deadends:
                continue
            rs_paths = rs.all_paths(
                to_rs_pose(current_position), to_rs_pose(goal), TURNING_RADIUS, 1
            )
            for rs_path in rs_paths:
                if path_collide_with_obstacles(rs_path, obstacles):
                    continue
                new_path = current_path + [rs_path]
                new_remaining_goals = remaining_goals[:i] + remaining_goals[i + 1 :]
                valid_path = dfs(goal, new_remaining_goals, new_path, memo, deadends)
                if valid_path:
                    if len(shortest_path) == 0 or sum(
                        path.total_length for path in valid_path
                    ) < sum(path.total_length for path in shortest_path):
                        shortest_path = valid_path
        if shortest_path:
            memo[state_key] = shortest_path
        else:
            deadends.add(state_key)
        return shortest_path

    return dfs(start, goals, [], memo, deadends)


def find_shortest_path_from_remaining_goals_bfs(
    start: Position, goals: List[Position], obstacles: List[Obstacle]
) -> List[rs.Path]:
    """
    Find the shortest path from the remaining goals using BFS.
    """
    memo = {}
    deadends = set()
    queue = deque([(start, goals, [])])

    while queue:
        current_position, remaining_goals, current_path = queue.popleft()

        if not remaining_goals:
            return current_path

        # Create a unique key for the current state
        state_key = (current_position, tuple(remaining_goals))
        if state_key in memo:
            continue
        if state_key in deadends:
            continue

        shortest_path = []
        for i, goal in enumerate(remaining_goals):
            rs_paths = rs.all_paths(
                to_rs_pose(current_position), to_rs_pose(goal), TURNING_RADIUS, 1
            )
            for rs_path in rs_paths:
                if path_collide_with_obstacles(rs_path, obstacles):
                    continue
                new_path = current_path + [rs_path]
                new_remaining_goals = remaining_goals[:i] + remaining_goals[i + 1 :]
                queue.append((goal, new_remaining_goals, new_path))

                if not shortest_path or sum(
                    path.total_length for path in new_path
                ) < sum(path.total_length for path in shortest_path):
                    shortest_path = new_path

        if shortest_path:
            memo[state_key] = shortest_path
            # update_plot(start, obstacles, goals, shortest_path)
        else:
            deadends.add(state_key)

    return []


# TODO: Implement the following function and fix the errors.
def find_path_deadends(
    goals: List[Position], obstacles: List[Obstacle]
) -> List[Position]:
    deadends = set()
    for i, start in enumerate(goals):
        for j, goal in enumerate(goals):
            if i == j:
                continue
            rs_paths = rs.all_paths(
                to_rs_pose(start), to_rs_pose(goal), TURNING_RADIUS, 1
            )
            is_deadend = True
            for rs_path in rs_paths:
                if not path_collide_with_obstacles(rs_path, obstacles):
                    is_deadend = False
                    break
            if is_deadend:
                deadends.add((Position(start.x, start.y, start.theta), goal))
                break
    return deadends


# TODO: Implement the following function and fix the errors.
def find_shortest_path_from_remaining_goals_greedy(
    start: Position, goals: List[Position], obstacles: List[Obstacle]
) -> List[rs.Path]:
    """
    Find the shortest path from the remaining goals using a greedy approach.
    """
    goal_sequence = nearest_neighbor_tsp(start, goals.copy())[1:]
    shortest_path: List[rs.Path] = []
    current_position = start

    for goal in goal_sequence:
        rs_paths = rs.all_paths(
            to_rs_pose(current_position), to_rs_pose(goal), TURNING_RADIUS, 1
        )
        rs_paths_sorted = rs.sort_all_paths_by_shortest_first(rs_paths)
        best_rs_path = None
        collision_obstacles = []
        for rs_path in rs_paths_sorted:
            collision = path_collide_with_obstacles(rs_path, obstacles)
            if not collision:
                best_rs_path = rs_path
                current_position = from_rs_pose(best_rs_path.end_pose)
                break
            else:
                collision_obstacles.append(collision)
        while not best_rs_path:
            for i in range(len(collision_obstacles)):
                best_rs_path = avoid_obstacle(
                    current_position, goal, collision_obstacles[i], rs_paths_sorted[i]
                )
                if best_rs_path and not path_collide_with_obstacles(
                    best_rs_path, obstacles
                ):
                    break
            print("No path found")
            return []

        shortest_path.append(best_rs_path)

        # update_plot(start, obstacles, goals, shortest_path)

    return shortest_path


def run_pathfinding(start: Position, obstacles: List[Obstacle]):
    """
    Run the pathfinding algorithm to generate a path avoiding obstacles.
    """
    initial_path: List[rs.Path] = []
    final_path: List[rs.Path] = []
    commands = []
    obstacle_ids = []
    goals: List[Position] = []
    endpoints = [start]


    start_time = time.time()  # Start the timer

    obstacles = sort_obstacles_by_distance(start, obstacles)

    for obstacle in obstacles:
        goal = set_goal(obstacle)
        goals.append(goal)

    # final_path = find_shortest_path_from_remaining_goals_greedy(start, goals, obstacles)

    final_path = find_shortest_path_from_remaining_goals_dfs(start, goals, obstacles)
    # final_path = find_shortest_path_from_remaining_goals_bfs(start, goals, obstacles)
    print(f"Final path length: {sum(path.total_length for path in final_path):.2f}cm")

    end_time = time.time()  # Stop the timer
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time:.2f} seconds")

    for path in final_path:
        obstacle_id = next(
            (
                goal
                for goal in goals
                if goal.x == path.end_pose[0] and goal.y == path.end_pose[1]
            ),
            None,
        ).obstacle.index

        # Convert segments to commands using the selected obstacle ID
        commands = convert_segments_to_commands(path.segments, commands, obstacle_id)

    json_commands = convert_commands_to_json(commands)
    return (goals, final_path, json_commands)


def save_commands_to_txt(commands, filename="commands.txt"):
    """
    Saves the commands to a text file in the specified format.

    Parameters:
    commands (list): List of command dictionaries.
    filename (str): The name of the output text file.
    """
    with open(filename, "w", encoding="utf-8") as file:
        for command in commands:
            # Write each command as a JSON string to the file
            file.write(json.dumps(command) + "\n")
        file.write("arrived\n")  # Append "arrived" at the end of the commands


def main(command):
    """
    Main function to read obstacles from a file, run pathfinding, and display the plot.
    """
    # with open("obstacles.txt", "r", encoding="utf-8") as file:
    #     command = file.readline().strip()
    # print(command)

    if command.startswith("obstacles"):
        # Extract obstacles data from the client command
        obstacles_str = command.split(" ", 1)[1]
        obstacles = parse_obstacles(obstacles_str)
        start = Position(10, 0, Direction.N.value)

        goals, final_path, commands = run_pathfinding(start, obstacles)
        file_path = "./commands.txt"
        save_commands_to_txt(commands, file_path)

        # Show the plot after everything has been drawn


if __name__ == "__main__":
    main()
