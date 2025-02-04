# @title
import heapq
import time
import os

# Directions and their corresponding forward moves
directions = {
    'north': (0, -1),
    'south': (0, 1),
    'east': (1, 0),
    'west': (-1, 0),
}

# Pivot rules
pivots = {
    'north': {'left': 'west', 'right': 'east'},
    'south': {'left': 'east', 'right': 'west'},
    'east': {'left': 'north', 'right': 'south'},
    'west': {'left': 'south', 'right': 'north'},
}

# A* heuristic (Manhattan Distance)
def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# Modified A* Pathfinding Algorithm
def astar(start, goal, start_direction, obstacles):
    open_list = []
    heapq.heappush(open_list, (0, start, start_direction, []))
    closed_list = set()

    while open_list:
        cost, current_pos, current_dir, path = heapq.heappop(open_list)

        if current_pos == goal:
            return path + [(current_pos, 'arrived')]

        closed_list.add((current_pos, current_dir))

        # Forward move
        new_pos = (current_pos[0] + directions[current_dir][0],
                   current_pos[1] + directions[current_dir][1])
        if (new_pos, current_dir) not in closed_list and new_pos not in obstacles:
            new_cost = cost + 1
            heapq.heappush(open_list, (new_cost + heuristic(new_pos, goal), new_pos, current_dir, path + [(current_pos, 'forward')]))

        # Pivot moves
        for pivot in ['left', 'right']:
            new_dir = pivots[current_dir][pivot]
            if (current_pos, new_dir) not in closed_list:
                new_cost = cost + 1
                heapq.heappush(open_list, (new_cost + heuristic(current_pos, goal), current_pos, new_dir, path + [(current_pos, f'pivot {pivot}')]))

    return None

# Nearest Neighbor TSP approximation
def nearest_neighbor_tsp(start, goals):
    order = [start]
    current = start
    remaining_goals = goals.copy()
    while remaining_goals:
        next_goal = min(remaining_goals, key=lambda g: heuristic(current, g))
        remaining_goals.remove(next_goal)
        order.append(next_goal)
        current = next_goal
    return order

# Pivot until the car is facing the desired direction
def pivot_to_direction(current_dir, target_dir, current_pos):
    path = []
    while current_dir != target_dir:
        if pivots[current_dir]['left'] == target_dir:
            current_dir = pivots[current_dir]['left']
            path.append((current_pos, 'pivot left'))
        else:
            current_dir = pivots[current_dir]['right']
            path.append((current_pos, 'pivot right'))
    return path, current_dir

# Ensure the car approaches the goal from the correct position and faces forward
def approach_goal(start, goal_pos, current_direction, obstacles):
    path_segment = astar(start, goal_pos, current_direction, obstacles)
    if path_segment:
        final_direction = current_direction
        for _, move in path_segment:
            if move.startswith('pivot'):
                final_direction = pivots[final_direction][move.split()[1]]
        final_pivots, final_direction = pivot_to_direction(final_direction, 'north', goal_pos)
        path_segment += final_pivots
    return path_segment, final_direction

# Ensure the car approaches the goal from the correct position and faces forward
def approach_goal(start, goal_pos, current_direction, obstacles):
    path_segment = astar(start, goal_pos, current_direction, obstacles)
    if path_segment:
        final_direction = current_direction
        for _, move in path_segment:
            if move.startswith('pivot'):
                final_direction = pivots[final_direction][move.split()[1]]
        final_pivots, final_direction = pivot_to_direction(final_direction, 'north', goal_pos)
        path_segment += final_pivots
    return path_segment, final_direction

def display_grid_with_animation(grid_size, goals, permanent_obstacles, active_obstacles, car_path, picture_spots, delay=0.5):
    display_grid = [['.' for _ in range(grid_size)] for _ in range(grid_size)]
    for gx, gy in goals:
        display_grid[gy][gx] = 'G'

    for (ox, oy), name in permanent_obstacles:
        display_grid[oy][ox] = name[0].upper()

    for (ox, oy), name in active_obstacles:
        display_grid[oy][ox] = name.lower()

    for (x, y), move in car_path:
        clear_console()

        # Update the grid with the car's position and path
        for row in range(grid_size):
            row_str = ''
            for col in range(grid_size):
                if (col, row) == (x, y):
                    row_str += 'C'  # Mark the car
                elif display_grid[row][col] == '.':
                    if (col, row) in picture_spots:
                        row_str += 'T'  # Mark picture spot
                    else:
                        row_str += display_grid[row][col]
                else:
                    row_str += display_grid[row][col]
            print(row_str)

        print(f"Move: {move}")
        time.sleep(delay)

# Clear the console (for animation)
def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')


def determine_goal(permanent_obstacle):
    (x, y), direction = permanent_obstacle

    # Calculate the goal position based on the direction of the permanent obstacle
    if direction == 'N':
        return (x, y + 1)
    elif direction == 'S':
        return (x, y - 1)
    elif direction == 'E':
        return (x - 1, y)
    elif direction == 'W':
        return (x + 1, y)

def simplify_path(full_path):
    simplified_path = []
    i = 0

    while i < len(full_path):
        current_pos, current_move = full_path[i]

        if i + 3 < len(full_path):
            next_pos, next_move = full_path[i + 1]
            next_next_pos, next_next_move = full_path[i + 2]
            following_move_pos, following_move = full_path[i + 3]

            # Detect two consecutive pivots in the same direction followed by forward
            if (current_move.startswith('pivot') and next_move.startswith('pivot') and
                current_move.split()[1] == next_move.split()[1] and
                next_next_move == 'forward' and
                following_move == 'forward'):

                # Replace the second forward with a 180 turn at the last forward position
                simplified_path.append((following_move_pos, '180 turn'))
                i += 4  # Skip over the four moves (two pivots + two forwards)
                continue

        # If no special case is detected, just add the move as-is
        simplified_path.append((current_pos, current_move))
        i += 1

    return simplified_path


def generate_active_obstacles(goal, permanent_obstacle):
    x, y = goal
    active_obstacles = set()
    _, direction = permanent_obstacle

    if direction == 'N':  # North
        active_obstacles.add(((x, y - 1), 'n'))
        active_obstacles.add(((x - 1, y), 'n'))
        active_obstacles.add(((x + 1, y), 'n'))
    elif direction == 'S':
        active_obstacles.add(((x, y + 1), 's'))
        active_obstacles.add(((x - 1, y), 's'))
        active_obstacles.add(((x + 1, y), 's'))
    elif direction == 'E':
        active_obstacles.add(((x + 1, y), 'e'))
        active_obstacles.add(((x, y - 1), 'e'))
        active_obstacles.add(((x, y + 1), 'e'))
    elif direction == 'W':
        active_obstacles.add(((x - 1, y), 'w'))
        active_obstacles.add(((x, y - 1), 'w'))
        active_obstacles.add(((x, y + 1), 'w'))

    return active_obstacles

def main():
    start = (0, 19)  # Starting position
    grid_size = 20   # Grid size

    # Input from user
    permanent_obstacles = [
        ((10, 15), 'N'),
        ((16, 3), 'S'),
        ((6, 1), 'E'),
        ((1, 10), 'S'),
        ((5, 2), 'N'),
        ((19, 4), 'E'),
        ((14, 11), 'S'),
        ((9, 18), 'S')
    ]

    # Initialize all obstacles and goals
    all_obstacles = {}
    goals = []

    for permanent_obstacle in permanent_obstacles:
        goal = determine_goal(permanent_obstacle)
        goals.append(goal)
        all_obstacles[goal] = {
            'permanent': permanent_obstacle,
            'active': set()  # Initialize active obstacles as empty
        }

    # Path and goal tracking
    full_path = []
    picture_spots = set()
    current_position = start
    current_direction = 'north'
    completed_goals = set()

    # Perform nearest neighbor TSP to determine goal sequence
    goal_sequence = nearest_neighbor_tsp(start, goals.copy())[1:]

    for next_goal in goal_sequence:
        # Generate active obstacles for the current goal
        all_obstacles[next_goal]['active'] = generate_active_obstacles(next_goal, all_obstacles[next_goal]['permanent'])

        current_obstacles = set(permanent_obstacles)  # Always include all permanent obstacles
        current_obstacles.update(all_obstacles[next_goal]['active'])  # Add active obstacles for the current goal

        obstacle_coords = {coord for coord, _ in current_obstacles}

        path_segment, new_direction = approach_goal(current_position, next_goal, current_direction, obstacle_coords)
        if path_segment is None:
            print(f"Cannot find a path to {next_goal}.")
            continue

        full_path.extend(path_segment)
        current_position = next_goal
        current_direction = new_direction
        completed_goals.add(next_goal)
        #full_path.append((current_position, 'take picture'))
        picture_spots.add(current_position)

        # Display the grid with permanent and active obstacles
        #display_grid_with_animation(grid_size, [next_goal], permanent_obstacles, all_obstacles[next_goal]['active'], path_segment, picture_spots)

        # Clear active obstacles after reaching the goal
        all_obstacles[next_goal]['active'] = set()




    num_permanent_obstacles = len(permanent_obstacles)
    simplified_path = simplify_path(full_path)
    arrived_count = 0
    for step in simplified_path:
      if step[1] == 'arrived':
        arrived_count += 1
        if arrived_count >= num_permanent_obstacles:
          print(step)
          break
      print(step)

if __name__ == "__main__":
    main()