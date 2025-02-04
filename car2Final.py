import json
import math
import time
from itertools import permutations
from collections import deque
from typing import List, Tuple
#import matplotlib.pyplot as plt
#from matplotlib import patches
import rsplan as rs
from utils import Position, Obstacle, Direction, Goal, from_rs_pose, to_rs_pose

TURNING_RADIUS = 22.5
OBSTACLE_CLEARANCE = 30
GOAL_OBSTACLE_OFFSET = 50

# plt.ion()  # Turn on interactive mode
# fig, ax = plt.subplots(figsize=(8, 8))
# ax.set_aspect("equal", adjustable="box")
# ax.set_xlim(0, 200)
# ax.set_ylim(0, 200)
# ax.set_xticks(range(0, 201, 10))
# ax.set_yticks(range(0, 201, 10))
# ax.set_xlabel("X Coordinate")
# ax.set_ylabel("Y Coordinate")
# ax.set_title("Full Path with Obstacles")
# ax.grid(True)


# def update_plot(
#     start: Position,
#     obstacles: List[Obstacle],
#     goals: List[Goal],
#     paths: List[rs.Path],
# ):
#     """Updates the plot with new obstacles, start position, and commands."""
#     ax.clear()
#     ax.set_aspect("equal", adjustable="box")
#     ax.set_xlim(0, 200)
#     ax.set_ylim(0, 200)
#     ax.set_xticks(range(0, 200, 10))
#     ax.set_yticks(range(0, 200, 10))
#     ax.set_xlabel("X Coordinate")
#     ax.set_ylabel("Y Coordinate")
#     ax.set_title("Full Path with Obstacles")
#     ax.grid(True)

#     for goal in goals:
#         arrow = patches.Arrow(
#             goal.x - 5 * math.cos(goal.theta),
#             goal.y - 5 * math.sin(goal.theta),
#             30 * math.cos(goal.theta),
#             30 * math.sin(goal.theta),
#             width=20,
#             facecolor="black",
#         )
#         ax.add_patch(arrow)

#     # Plot obstacles
#     for obstacle in obstacles:
#         ax.plot(obstacle.x, obstacle.y, "ro", markersize=6)  # Red circles for obstacles
#         square_size = obstacle.width
#         half_size = square_size / 2
#         square = patches.Rectangle(
#             (obstacle.x - half_size, obstacle.y - half_size),
#             square_size,
#             square_size,
#             facecolor="red",
#             fill=True,
#             alpha=0.5,
#             edgecolor="white",
#         )
#         ax.add_patch(square)
#         ax.text(
#             obstacle.x,
#             obstacle.y,
#             str(obstacle.index),
#             fontsize=12,
#             ha="center",
#             va="center",
#             color="blue",
#         )

#     for index, path in enumerate(paths):
#         x_coords, y_coords, _ = path.coordinates_tuple()
#         ax.plot(x_coords, y_coords, label=(f"Path: {index + 1}"))

#     # Plot start position
#     ax.plot(start.x, start.y, "go")  # Green circle for start position

#     start_arrow = patches.Arrow(
#         start.x - 5 * math.cos(start.theta),
#         start.y - 5 * math.sin(start.theta),
#         30 * math.cos(start.theta),
#         30 * math.sin(start.theta),
#         width=20,
#         facecolor="black",
#     )
#     ax.add_patch(start_arrow)

#     ax.legend()
#     plt.draw()
#     plt.pause(0.01)  # Pause to update the plot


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
):
    """
    Check if a Reeds-Shepp path collides with any obstacles.
    """
    for obstacle in obstacles:
        if is_obstacle_in_reeds_shepp_path(path_rs, obstacle):
            return obstacle
    return False


def is_obstacle_in_reeds_shepp_path(
    path_rs: rs.Path, obstacle: Obstacle
):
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
            obstacle.width + OBSTACLE_CLEARANCE,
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


# def set_goal(obstacle: Obstacle, offset) -> Goal:
#     """
#     Set a goal position based on the obstacle's position and direction.
#     """
#     direction = obstacle.direction
#     x, y = obstacle.x, obstacle.y

#     offsets = {
#         Direction.N: (0, offset, Direction.S.value),
#         Direction.S: (0, -offset, Direction.N.value),
#         Direction.E: (offset, 0, Direction.W.value),
#         Direction.W: (-offset, 0, Direction.E.value),
#     }

#     if direction not in offsets:
#         raise ValueError("Invalid direction")

#     dx, dy, new_dir = offsets[direction]
#     new_x, new_y = x + dx, y + dy

#     return Goal(new_x, new_y, new_dir, obstacle)


# def set_goal(obstacle: Obstacle, obstacles) -> Goal:
#     """
#     Set a goal position based on the obstacle's position and direction.
#     Tries goal_obstacle_offset values from 50 down to 30 in steps of 5.
#     If a valid path is found with any offset, it returns the goal.
#     """
#     direction = obstacle.direction
#     x, y = obstacle.x, obstacle.y

#     offsets = {
#         Direction.N: (0, 1, Direction.S.value),
#         Direction.S: (0, -1, Direction.N.value),
#         Direction.E: (1, 0, Direction.W.value),
#         Direction.W: (-1, 0, Direction.E.value),
#     }

#     if direction not in offsets:
#         raise ValueError("Invalid direction")

#     dx_mult, dy_mult, new_dir = offsets[direction]

#     for offset in range(50, 29, -5):  # Try offsets from 50 down to 30
#         new_x = x + dx_mult * offset
#         new_y = y + dy_mult * offset

#         # Create the goal with this offset
#         goal = Goal(new_x, new_y, new_dir, obstacle)

#         # Try finding a valid path with this goal
#         rs_paths = rs.all_paths(
#             to_rs_pose(Position(x, y, new_dir)),
#             to_rs_pose(Position(new_x, new_y, new_dir)),
#             TURNING_RADIUS,
#             1
#         )

#         # Check if any path avoids obstacles
#         for rs_path in rs_paths:
#             if not path_collide_with_obstacles(rs_path, obstacles):
#                 return goal  # Return goal if path found

#     # If no valid goal was found, print no path found
#     print(f"No path found for obstacle {obstacle.index} with offsets 50 to 30.")
#     return None



def heuristic(a: Position, b: Position):
    """
    Calculate the Manhattan distance between two positions.
    """
    return abs(a.x - b.x) + abs(a.y - b.y)


def sort_obstacles_by_distance(
    start: Position, obstacles: List[Obstacle]
) -> List[Obstacle]:
    """
    Sort the obstacles by their distance from the start position.
    """
    return sorted(obstacles, key=lambda o: heuristic(start, Position(o.x, o.y, 0)))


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


# def find_shortest_path_from_remaining_goals_dfs(
#     start: Position, goals: List[Position], obstacles: List[Obstacle]
# ):
#     """
#     Find the shortest path from the remaining goals.
#     """
#     memo = {}
#     deadends = find_path_deadends(goals, obstacles)

#     def dfs(
#         current_position: Position,
#         remaining_goals: List[Position],
#         current_path: List[rs.Path],
#         memo: dict,
#         deadends: set,
#     ) -> List[rs.Path]:
#         if not remaining_goals:
#             return current_path

#         # Create a unique key for the current state
#         state_key = (current_position, tuple(remaining_goals))
#         if state_key in memo:
#             return memo[state_key]
#         if state_key in deadends:
#             return []

#         shortest_path: List[rs.Path] = []
#         for i, goal in enumerate(remaining_goals):
#             if (start, goal) in deadends:
#                 continue
#             rs_paths = rs.all_paths(
#                 to_rs_pose(current_position), to_rs_pose(goal), TURNING_RADIUS, 1
#             )
#             for rs_path in rs_paths:
#                 if path_collide_with_obstacles(rs_path, obstacles) or path_outside_arena(rs_path):
#                     continue
#                 new_path = current_path + [rs_path]
#                 new_remaining_goals = remaining_goals[:i] + remaining_goals[i + 1 :]
#                 valid_path = dfs(goal, new_remaining_goals, new_path, memo, deadends)
#                 if valid_path:
#                     if len(shortest_path) == 0 or sum(
#                         path.total_length for path in valid_path
#                     ) < sum(path.total_length for path in shortest_path):
#                         shortest_path = valid_path
#         if shortest_path:
#             memo[state_key] = shortest_path
#             # update_plot(start, obstacles, goals, shortest_path)
#         else:
#             deadends.add(state_key)
#         return shortest_path

#     return dfs(start, goals, [], memo, deadends)


def find_deepest_path_from_remaining_goals_dfs(
    start: Position, goals: List[Position], obstacles: List[Obstacle]
):
    """
    Find the deepest path (that reaches the most goals) from the remaining goals.
    """
    memo = {}
    deadends = set()  # Store positions that are true deadends after full exploration

    def dfs(
        current_position: Position,
        remaining_goals: List[Position],
        current_path: List[rs.Path],
        goals_reached: int,
        memo: dict,
        deadends: set,
    ) -> (List[rs.Path], int):
        # If there are no remaining goals, return the current path and the number of goals reached
        if not remaining_goals:
            return current_path, goals_reached

        # Create a unique key for the current state (position and remaining goals)
        state_key = (current_position, tuple(remaining_goals))
        if state_key in memo:
            return memo[state_key]
        if state_key in deadends:
            return current_path, goals_reached  # Return current path if it's a deadend

        deepest_path: List[rs.Path] = current_path
        max_goals_reached = goals_reached

        # Flag to track if any valid path was found from this state
        valid_path_found = False

        for i, goal in enumerate(remaining_goals):
            # Generate possible paths to the goal
            rs_paths = rs.all_paths(
                to_rs_pose(current_position), to_rs_pose(goal), TURNING_RADIUS, 1
            )
            for rs_path in rs_paths:
                # Skip paths that collide with obstacles or go outside the arena
                if path_collide_with_obstacles(rs_path, obstacles) or path_outside_arena(rs_path):
                    continue

                # Explore the new path and attempt to reach more goals
                new_path = current_path + [rs_path]
                new_remaining_goals = remaining_goals[:i] + remaining_goals[i + 1 :]

                # Recursively attempt to reach the remaining goals
                valid_path, valid_goals_reached = dfs(
                    goal, new_remaining_goals, new_path, goals_reached + 1, memo, deadends
                )

                # If a valid path is found, mark this state as having at least one valid continuation
                if valid_path:
                    valid_path_found = True

                # Update if this path reaches more goals, or if it reaches the same number of goals but is shorter
                if valid_goals_reached > max_goals_reached or (
                    valid_goals_reached == max_goals_reached
                    and sum(path.total_length for path in valid_path) < sum(path.total_length for path in deepest_path)
                ):
                    deepest_path = valid_path
                    max_goals_reached = valid_goals_reached

        # If no valid path was found, mark this state as a deadend
        if not valid_path_found:
            deadends.add(state_key)

        # Memoize the result for this state
        memo[state_key] = (deepest_path, max_goals_reached)

        return deepest_path, max_goals_reached

    # Start the search
    return dfs(start, goals, [], 0, memo, deadends)


def find_deepest_path_from_remaining_goals_bfs(
    start: Position, goals: List[Position], obstacles: List[Obstacle]
) -> (List[rs.Path], int):
    """
    Find the deepest path (that reaches the most goals) using BFS.
    """
    memo = {}
    deadends = set()
    queue = deque([(start, goals, [], 0)])  # The 4th element is the number of goals reached
    deepest_path = []
    max_goals_reached = 0

    while queue:
        current_position, remaining_goals, current_path, goals_reached = queue.popleft()

        # If no remaining goals, return the current path and goals reached
        if not remaining_goals:
            return current_path, goals_reached

        # Create a unique key for the current state
        state_key = (current_position, tuple(remaining_goals))
        if state_key in memo:
            continue
        if state_key in deadends:
            continue

        for i, goal in enumerate(remaining_goals):
            rs_paths = rs.all_paths(
                to_rs_pose(current_position), to_rs_pose(goal), TURNING_RADIUS, 1
            )
            for rs_path in rs_paths:
                # Skip paths that collide with obstacles or are outside the arena
                if path_collide_with_obstacles(rs_path, obstacles) or path_outside_arena(rs_path):
                    continue

                new_path = current_path + [rs_path]
                new_remaining_goals = remaining_goals[:i] + remaining_goals[i + 1 :]

                # Add the new state to the queue
                queue.append((goal, new_remaining_goals, new_path, goals_reached + 1))

                # Update the deepest path and the number of goals reached
                if goals_reached + 1 > max_goals_reached or (
                    goals_reached + 1 == max_goals_reached and
                    sum(path.total_length for path in new_path) < sum(path.total_length for path in deepest_path)
                ):
                    deepest_path = new_path
                    max_goals_reached = goals_reached + 1

        # Memoize this state
        memo[state_key] = (current_path, goals_reached)

        # If no valid path was found, add this state to deadends
        if not remaining_goals:
            deadends.add(state_key)

    # If the queue is empty and no complete path was found, return the deepest path found
    return deepest_path, max_goals_reached



def path_outside_arena(path: rs.Path) -> bool:
    """
    Check if the path goes outside the arena.
    """
    for waypoint in path.waypoints():
        x, y = waypoint.x, waypoint.y
        if x < 0 or x > 200 or y < 0 or y > 200:
            return True
    return False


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


def run_pathfinding(start: Position, obstacles: List[Obstacle]):
    """
    Run the pathfinding algorithm to generate a path avoiding obstacles.
    """
    final_path: List[rs.Path] = []
    commands = []
    obstacle_ids = []
    goals: List[Position] = []

    #update_plot(start, obstacles, goals, final_path)

    #start_time = time.time()  # Start the timer

    obstacles = sort_obstacles_by_distance(start, obstacles)
    for obstacle in obstacles:
        goal = set_goal(obstacle)
        goals.append(goal)
        #print(obstacle)

    # final_path = find_shortest_path_from_remaining_goals_greedy(start, goals, obstacles)

    #final_path = find_shortest_path_from_remaining_goals_dfs(start, goals, obstacles)
    
    
    #init variables for bfs
    no_of_goals_bfs = 0
    bfs_path = []
    
    dfs_path, no_of_goals_dfs = find_deepest_path_from_remaining_goals_dfs(start, goals, obstacles)
    # if 8 obstacles, and complete path, no need to run bfs, else run bfs
    if (len(obstacles) != 8) or (len(obstacles) == 8 and no_of_goals_dfs != 8):
        print("BFS time")
        bfs_path, no_of_goals_bfs = find_deepest_path_from_remaining_goals_bfs(start, goals, obstacles)
    

    final_path = dfs_path
    
    if no_of_goals_bfs < no_of_goals_dfs:
        final_path = dfs_path
    elif no_of_goals_bfs > no_of_goals_dfs:
        final_path = bfs_path
    else:
        if len(bfs_path) < len(dfs_path):
            final_path = bfs_path
        else:
            final_path = dfs_path

    #print(final_path)
    #print(no_of_goals)
    # final_path = find_shortest_path_from_remaining_goals_bfs(start, goals, obstacles)
    #print(f"Final path length: {sum(path.total_length for path in final_path):.2f}cm")
    #update_plot(start, obstacles, goals, final_path)
    '''
    end_time = time.time()  # Stop the timer
    elapsed_time = end_time - start_time
    print(f"Elapsed time: {elapsed_time:.2f} seconds")
    '''
    for path in final_path:
        obstacle_id = next(
            (
                goal
                for goal in goals
                if goal.x == path.end_pose[0] and goal.y == path.end_pose[1] and math.isclose(goal.theta, path.end_pose[2])
            ),
            None,
        ).obstacle.index
        if (obstacle_id not in obstacle_ids) and (obstacle_id is not None):
            obstacle_ids.append(obstacle_id)
        #print(obstacle_id)
        # Convert segments to commands using the selected obstacle ID
        commands = convert_segments_to_commands(path.segments, commands, obstacle_id)

    json_commands = convert_commands_to_json(commands)
    print("Done: " + str(len(goals)) + " total goals reached ====================================!!!")
    return (goals, final_path, json_commands)


# def run_pathfinding(start: Position, obstacles: List[Obstacle]):
#     """
#     Run the pathfinding algorithm to generate a path avoiding obstacles.
#     """
#     final_path: List[rs.Path] = []
#     commands = []
#     obstacle_ids = []
#     goals: List[Position] = []

#     update_plot(start, obstacles, goals, final_path)

#     start_time = time.time()  # Start the timer

#     obstacles = sort_obstacles_by_distance(start, obstacles)

#     for obstacle in obstacles:
#         goal = set_goal(obstacle, obstacles)
#         if goal is not None:
#             goals.append(goal)
#             print(obstacle)
#         else:
#             print(f"Skipping obstacle {obstacle.index} due to no valid path.")

#     # Proceed with pathfinding if we have valid goals
#     if goals:
#         final_path = find_shortest_path_from_remaining_goals_dfs(start, goals, obstacles)
#         print(f"Final path length: {sum(path.total_length for path in final_path):.2f}cm")
#         update_plot(start, obstacles, goals, final_path)
#     else:
#         print("No valid goals found.")

#     end_time = time.time()  # Stop the timer
#     elapsed_time = end_time - start_time
#     print(f"Elapsed time: {elapsed_time:.2f} seconds")

#     # Generate commands only if there is a valid path
#     if final_path:
#         for path in final_path:
#             obstacle_id = next(
#                 (
#                     goal
#                     for goal in goals
#                     if goal.x == path.end_pose[0] and goal.y == path.end_pose[1] and math.isclose(goal.theta, path.end_pose[2])
#                 ),
#                 None,
#             ).obstacle.index
#             if (obstacle_id not in obstacle_ids) and (obstacle_id is not None):
#                 obstacle_ids.append(obstacle_id)
#             print(obstacle_id)
#             commands = convert_segments_to_commands(path.segments, commands, obstacle_id)

#         json_commands = convert_commands_to_json(commands)
#         return (goals, final_path, json_commands)
#     else:
#         print("No path found.")
#         return (goals, [], [])



def save_commands_to_txt(commands, filename):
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

    

    if command.startswith("obstacles"):
        # Extract obstacles data from the client command
        obstacles_str = command.split(" ", 1)[1]
        obstacles = parse_obstacles(obstacles_str)
        start = Position(10, 0, Direction.N.value)

        goals, final_path, commands = run_pathfinding(start, obstacles)
        file_path = r"/home/pi/commands/received_commands.txt"
        save_commands_to_txt(commands, file_path)
        '''
        # Show the plot after everything has been drawn
        update_plot(start, obstacles, goals, final_path)

        plt.ioff()  # Turn off interactive mode
        plt.show()  # Display the plot
        '''


if __name__ == "__main__":
    main()
