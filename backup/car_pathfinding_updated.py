import heapq
import time
import os
import re

class CarPathfinding:
    directions = {
        'north': (0, -1),
        'south': (0, 1),
        'east': (1, 0),
        'west': (-1, 0),
    }

    pivots = {
        'north': {'left': 'west', 'right': 'east'},
        'south': {'left': 'east', 'right': 'west'},
        'east': {'left': 'north', 'right': 'south'},
        'west': {'left': 'south', 'right': 'north'},
    }

    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def astar(self, start, goal, start_direction, obstacles):
        open_list = []
        heapq.heappush(open_list, (0, start, start_direction, []))
        closed_list = set()

        while open_list:
            cost, current_pos, current_dir, path = heapq.heappop(open_list)

            if current_pos == goal:
                return path + [(current_pos, 'arrived')]

            closed_list.add((current_pos, current_dir))

            # Forward move
            new_pos = (current_pos[0] + self.directions[current_dir][0],
                       current_pos[1] + self.directions[current_dir][1])

            # Check if the new position is valid (not negative and not an obstacle)
            if (new_pos, current_dir) not in closed_list and new_pos not in obstacles:
                if new_pos[0] >= 0 and new_pos[1] >= 0:  # Ensure it doesn't go out of bounds
                    new_cost = cost + 1
                    heapq.heappush(open_list, (new_cost + self.heuristic(new_pos, goal), new_pos, current_dir, path + [(current_pos, 'forward')]))

            # Pivot moves
            for pivot in ['left', 'right']:
                new_dir = self.pivots[current_dir][pivot]
            
                # Check forward move after pivot
                pivot_pos = (current_pos[0] + self.directions[new_dir][0],
                             current_pos[1] + self.directions[new_dir][1])

                # Check if pivot position is out of bounds
                if pivot_pos[0] >= 0 and pivot_pos[1] >= 0 and pivot_pos not in obstacles:
                    if (current_pos, new_dir) not in closed_list:
                        new_cost = cost + 1
                        heapq.heappush(open_list, (new_cost + self.heuristic(current_pos, goal), current_pos, new_dir, path + [(current_pos, f'pivot {pivot}')]))
                else:
                    # If pivot leads to out-of-bound coordinates, pivot the other direction
                    opposite_pivot = 'left' if pivot == 'right' else 'right'
                    opposite_dir = self.pivots[current_dir][opposite_pivot]

                    opposite_pivot_pos = (current_pos[0] + self.directions[opposite_dir][0],
                                          current_pos[1] + self.directions[opposite_dir][1])

                    if opposite_pivot_pos[0] >= 0 and opposite_pivot_pos[1] >= 0 and opposite_pivot_pos not in obstacles:
                        if (current_pos, opposite_dir) not in closed_list:
                            new_cost = cost + 1
                            heapq.heappush(open_list, (new_cost + self.heuristic(current_pos, goal), current_pos, opposite_dir, path + [(current_pos, f'pivot {opposite_pivot}')]))
        print("no path")
        return None


    def nearest_neighbor_tsp(self, start, goals):
        order = [start]
        current = start
        remaining_goals = goals.copy()
        while remaining_goals:
            next_goal = min(remaining_goals, key=lambda g: self.heuristic(current, g))
            remaining_goals.remove(next_goal)
            order.append(next_goal)
            current = next_goal
        return order

    def pivot_to_direction(self, current_dir, target_dir, current_pos):
        path = []
        while current_dir != target_dir:
            if self.pivots[current_dir]['left'] == target_dir:
                current_dir = self.pivots[current_dir]['left']
                path.append((current_pos, 'pivot left'))
            else:
                current_dir = self.pivots[current_dir]['right']
                path.append((current_pos, 'pivot right'))
        return path, current_dir

    def approach_goal(self, start, goal_pos, current_direction, obstacles):
        path_segment = self.astar(start, goal_pos, current_direction, obstacles)
        if path_segment:
            final_direction = current_direction
            for _, move in path_segment:
                if move.startswith('pivot'):
                    final_direction = self.pivots[final_direction][move.split()[1]]
        return path_segment, final_direction

    def simplify_path(self, full_path):
        # First, convert all moves to the new representation
        converted_path = []
        for pos, move in full_path:
            if move.startswith('pivot right'):
                converted_path.append((pos, 'b,000,000'))
            elif move.startswith('pivot left'):
                converted_path.append((pos, 'c,000,000'))
            elif move == 'forward':
                converted_path.append((pos, 'a,000,000'))
            else:
                converted_path.append((pos, move))

        # Now simplify the path
        simplified_path = []
        i = 0
        while i < len(converted_path):
            current_pos, current_move = converted_path[i]

            if i + 3 < len(converted_path):
                next_pos, next_move = converted_path[i + 1]
                next_next_pos, next_next_move = converted_path[i + 2]
                following_move_pos, following_move = converted_path[i + 3]

                # Detect two consecutive pivots in the same direction followed by two forwards
                if (current_move == 'b,000,000' and next_move == 'b,000,000' and
                    next_next_move == 'a,000,000' and following_move == 'a,000,000'):
                    simplified_path.append((following_move_pos, '180 turn right'))
                    i += 4  # Skip over the four moves (two pivots + two forwards)
                    continue

                if (current_move == 'c,000,000' and next_move == 'c,000,000' and
                    next_next_move == 'a,000,000' and following_move == 'a,000,000'):
                    simplified_path.append((following_move_pos, '180 turn left'))
                    i += 4  # Skip over the four moves (two pivots + two forwards)
                    continue

            # If no simplification was possible, add the current move as is
            simplified_path.append((current_pos, current_move))
            i += 1

        return simplified_path


    def generate_active_obstacles(self, goal, permanent_obstacle):
        x, y = goal
        active_obstacles = set()
        _, direction, _ = permanent_obstacle

        if direction == 'N':
            active_obstacles.add(((x, y + 1), 'n'))
            active_obstacles.add(((x - 1, y), 'n'))
            active_obstacles.add(((x + 1, y), 'n'))
        elif direction == 'S':
            active_obstacles.add(((x, y - 1), 's'))
            active_obstacles.add(((x - 1, y), 's'))
            active_obstacles.add(((x + 1, y), 's'))
        elif direction == 'E':
            active_obstacles.add(((x - 1, y), 'e'))
            active_obstacles.add(((x, y - 1), 'e'))
            active_obstacles.add(((x, y + 1), 'e'))
        elif direction == 'W':
            active_obstacles.add(((x + 1, y), 'w'))
            active_obstacles.add(((x, y - 1), 'w'))
            active_obstacles.add(((x, y + 1), 'w'))

        return active_obstacles

    def determine_goal(self, permanent_obstacle):
        (x, y), direction, _ = permanent_obstacle

        if direction == 'N':
            return (x, y - 2)
        elif direction == 'S':
            return (x, y + 2)
        elif direction == 'E':
            return (x + 2, y)
        elif direction == 'W':
            return (x - 2, y)

    def run_pathfinding(self, start, permanent_obstacles, grid_size=20):
        all_obstacles = {}
        goals = []
        full_path = []
        picture_spots = set()
        current_position = start
        current_direction = 'north'
        completed_goals = set()

        for permanent_obstacle in permanent_obstacles:
            goal = self.determine_goal(permanent_obstacle)
            goals.append(goal)
            all_obstacles[goal] = {
                'permanent': permanent_obstacle,
                'active': set()
            }

        goal_sequence = self.nearest_neighbor_tsp(start, goals.copy())[1:]

        for next_goal in goal_sequence:
            all_obstacles[next_goal]['active'] = self.generate_active_obstacles(next_goal, all_obstacles[next_goal]['permanent'])

            current_obstacles = set(permanent_obstacles)
            current_obstacles.update(all_obstacles[next_goal]['active'])

            obstacle_coords = {coord for obstacle in current_obstacles 
                   for coord in (obstacle[0],) if len(obstacle) >= 2}

            path_segment, new_direction = self.approach_goal(current_position, next_goal, current_direction, obstacle_coords)
            if path_segment is None:
                print(f"Cannot find a path to {next_goal}.")
                continue

            full_path.extend(path_segment)
            current_position = next_goal
            current_direction = new_direction
            completed_goals.add(next_goal)
            picture_spots.add(current_position)

        simplified_path = self.simplify_path(full_path)
        return simplified_path
    

def parse_obstacles(obstacles_str):
    obstacles = []
    for idx, obs in enumerate(obstacles_str.split(';'), 1):  # Start IDs from 1
        x, y, direction = obs.split(',')
        obstacles.append(((int(x), int(y)), direction, idx))  # Include obstacle ID
    return obstacles
    

def get_path_from_string_obstacles(start, obstacles_str):
    obstacles = parse_obstacles(obstacles_str)
    car_pathfinder = CarPathfinding()
    simplified_path = car_pathfinder.run_pathfinding(start, obstacles)
    return simplified_path, obstacles
    

def is_adjacent(pos1, pos2):
    """Check if two positions are adjacent on a grid."""
    x1, y1 = pos1
    x2, y2 = pos2
    return abs(x1 - x2) <= 1 and abs(y1 - y2) <= 1  # Adjacent if within 1 unit distance


def convert_commands(path, obstacles):
    converted_path = []
    obstacle_dict = {pos: obs_id for pos, _, obs_id in obstacles}  # Map obstacle positions to IDs
    processed_obstacles = set()  # To avoid appending img command multiple times for the same obstacle
    obstacle_count = 0

    for pos, move in path:
        print(f"Processing position: {pos}, move: {move}")  # Detailed command output

        if move == 'arrived':
            # Check proximity to obstacles only when 'arrived' at a position
            for obstacle_pos, obstacle_id in obstacle_dict.items():
                if is_adjacent(pos, obstacle_pos) and obstacle_id not in processed_obstacles:
                    print(f"Appending img command for obstacle ID: {obstacle_id} at position near {obstacle_pos}")
                    converted_path.append((pos, 'arrived'))
                    converted_path.append((pos, f'{{"img":{obstacle_id}}}'))
                    processed_obstacles.add(obstacle_id)
                    obstacle_count+=1
        
        if obstacle_count == len(obstacles):
            break

        # Handling other movement commands
        if move.startswith('a,000,000'):
            converted_path.append((pos, '{"command": ["d","010","090"]}'))
        elif move.startswith('b,000,000'):
            converted_path.append((pos, '{"command": ["b","000","000"]}'))
        elif move.startswith('c,000,000'):
            converted_path.append((pos, '{"command": ["c","000","000"]}'))
        elif move.startswith("180 turn right"):
            converted_path.append((pos, '{"command": ["b","000","000"]}'))
            converted_path.append((pos, '{"command": ["b","000","000"]}'))
        elif move.startswith("180 turn left"):
            converted_path.append((pos, '{"command": ["c","000","000"]}'))
            converted_path.append((pos, '{"command": ["c","000","000"]}'))
    
    # print(f"Final converted path: {converted_path}")  # Debug final path output
    return converted_path


def save_commands_to_file(commands_string, file_path):
    """
    Takes a string of commands, writes them to a text file line by line,
    and saves the file at the specified path.

    Args:
        commands_string (str): String containing the commands, with each command on a new line.
        file_path (str): The full path where the text file will be saved.
    """
    # Split the string into individual lines (commands)
    # commands_list = commands_string.strip().splitlines()
    
    # Write each command into the file
    try:
        with open(file_path, 'w') as file:
            for pos, command in commands_string:
                file.write(f"{command}\n")
        print(f"Commands successfully saved to {file_path}")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")


def combined_commands(converted_path):
    combined_path = []
    d_accumulator = 0
    previous_command = None
    previous_pos = None

    for pos, command in converted_path:
        # Check for 'img' command and append it immediately when found
        img_match = re.match(r'{"img":(\d+)}', command)
        if img_match:
            # If an 'img' command is encountered, add it right after the last processed command
            combined_path.append((pos, command))
            continue

        # Match the "d" command using regex pattern
        d_match = re.match(r'{"command": \["d","(\d{3})","090"\]}', command)

        if d_match:
            # Extract the middle portion (the value to be accumulated)
            d_value = int(d_match.group(1))

            if previous_command == "d" and previous_pos == pos:
                # Accumulate the middle value of consecutive "d" commands
                d_accumulator += d_value
            else:
                # Start a new accumulation for "d" commands
                if previous_command == "d": 
                    # If there was a previous "d" command, append it before moving forward
                    combined_command = f'{{"command": ["d","{d_accumulator:03}","090"]}}'
                    combined_path.append((previous_pos, combined_command))
                d_accumulator = d_value
                previous_pos = pos  # Keep track of the current position
            previous_command = "d"
        else:
            # If we encounter a non-"d" command, append the accumulated "d" command (if any)
            if previous_command == "d":
                # Add the accumulated "d" command to the combined path
                combined_command = f'{{"command": ["d","{d_accumulator:03}","090"]}}'
                combined_path.append((previous_pos, combined_command))
                d_accumulator = 0  # Reset the accumulator

            # Append the non-"d" command directly
            combined_path.append((pos, command))
            previous_command = None

    # At the end, if there are any unprocessed accumulated "d" commands, append them
    if previous_command == "d":
        combined_command = f'{{"command": ["d","{d_accumulator:03}","090"]}}'
        combined_path.append((previous_pos, combined_command))

    return combined_path



def main(command):
    #command = input("Enter: ")
    if command.startswith("obstacles"):
        # Extract obstacles data from the client command
        obstacles_str = command.split(" ", 1)[1]
        start_position = (0, 19)  # Define your start position
        path, obstacles = get_path_from_string_obstacles(start_position, obstacles_str)
        converted_path = convert_commands(path, obstacles)
        combined_path = combined_commands(converted_path)
        print(combined_path)
        #file_path = r'C:\Users\jeric\Downloads\received_commands.txt'
        file_path = r"/home/pi/commands/received_commands.txt"
        save_commands_to_file(combined_path, file_path)
'''
if __name__ == "__main__":
    main()
'''
