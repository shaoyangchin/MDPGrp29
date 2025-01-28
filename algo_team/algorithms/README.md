# Algorithm Server (Python)

**Table of Contents**

- [Algorithm Server (Python)](#algorithm-server-python)
- [Setup Instructions](#setup-instructions)
- [Quick Dive into the Repo](#quick-dive-into-the-repo)
  - [Directories](#directories)
  - [Where to start?](#where-to-start)
  - [Connection Protocol - FastAPI (HTTPS)](#connection-protocol---fastapi-https)
    - [Input Schema](#input-schema)
    - [Output Schema](#output-schema)
      - [Simulator Mode Output Schema](#simulator-mode-output-schema)
      - [Live Mode Output Schema](#live-mode-output-schema)

# Changable Variables
In `/algorithms/common/consts.py` directory
- All waypoints coordinate system [(x, y, radian)]
- Robot_width   (breadth)
- Robot_height  (length)
- Indoor        (boolean)
- MAX_X_ERR, MAX_Y_ERR (Dictate the node boundaries used in A* search)
- BACKWARDS_A_B_MULTIPLIER (Boundaries of potential obstacles in the path of the robot)
- ROBOT_MIN_CAMERA_DIST
- ROBOT_TURNING_RADIUS (Used in dubins path)
- TURNING_RADIUS (Used in stm_commands)

In `/algorithms/common/utils.py` directory
- euclidean function

In `/algorithms/robot/stm_commands.py` directory
- convert_segments_to_commands (Change according to the schema used in STM)
- original return is example
``` bash
[["left,77,forward,0", 4, 4, 2], ["center,0,forward,1", 8, 2, 1]]
[["command given to STM in string form (direction of turn, ??? (suspect is angle of turn, will need to adjust according to STM and test it out), direction of movement after turn, distance moved after turn)", x-coord end-pos, y-coord end-pos, direction-facing end-pos]]
```

In `main.py`
- SNAP is being added after every instruction of stm_commands to indicate when to take the photo
- example of SNAP command (probably)
``` bash
[["SNAP1", 4, 4, 2], ["SNAP2", 8, 2, 1]]
```
- FIN is used to indicate that algorithm has ended and can stop taking pictures, last live Command

# Setup Instructions

1. In the `/algorithms` directory, create a python virtual environment and activate it.

```bash
python -m venv .venv
. .venv/Scripts/activate # The .venv activation command might differ depending on your operating system
```

2. Install the required packages.

```bash
pip install -r requirements.txt
```

1. In the same directory (`/algorithms`), start the application.

```bash
uvicorn main:app --reload
```

And you are ready to start using the Algorithm Server! The server application is running on http://127.0.0.1:8000/.

To view the API Endpoint Docs, go to http://127.0.0.1:8000/docs.

**Script for quick startup:**

```bash
cd algorithms
. .venv/Scripts/activate
uvicorn main:app --reload
```

# Quick Dive into the Repo

## Directories

- `📁 arena/`: Defines the `Map` and `Obstacle` class and configure anything related to the navigational area.
- `📁 common/`: Contains commonly used variables and functions. E.g.: `constants`, `enums`, `types`, and `utils`.
- `📁 path_finding/`: The main algorithm related code can be found here!⭐
- `📁 robot/`: Defines the Robot's `moves` and `stm_commands` required to be interpretated by the Robot.
- `📁 simulator/`: Contains the python version of the simulator (Not used).
- `📁 tests/`: Contains python tests to test specific functionality

👉🏻 Entry Point: `main.py`

This is where the app creates an instance of the algorithm and search for the shortest hamiltonian path based on the input obstacles.

## Where to start?

1. Take a quick glance at the `📁 common/` directory's `consts.py`, `enums.py`, `types.py`, and `utils.py` to have a generic understanding of the app (except the algo).
2. Read and understand `path_finding/astar.py`.
   1. Note the output of the `search()` method.
3. Read and understand `path_finding/path_validation.py`.
4. Read and understand `path_finding/hamiltonian_path.py`.
   1. This class calls the Astar search method defined in the `astar.py`.
   2. Likewise, note the output of the `search()` method of this class.
5. [Optional] Read and understand `path_finding/dubins_path.py` (will not be used as the main algo due to the robot's actual curve not being a perfect circle).
6. Read `robot/stm_commands.py` to understand how the algorithm outputs are converted into stm commands.
   1. You might need to modify the `convert_segments_to_commands()` method if your schema defined by the STM / Robot is different.
7. Read `main.py`'s `main` method to see how everything ties together.

## Connection Protocol - FastAPI (HTTPS)

This Algorithm Repo uses FASTAPI and HTTPS + JSON protocol to transmit infomation to/fro the simulator/robot.

### Input Schema

```javascript
{
  cat: "obstacles",
  value: {
    obstacles: {
      id: int,        // obstacle_id
      x: int,         // in grid format
      y: int,         // in grid format
      d: int,         // direction of obstacle; 1: North; 2: South; 3: East; 4: West
    }[],
    mode: 0 | 1,      // 0: Task 1; 1: Task 2
  },
  server_mode: "simulator" | "live" | null,                                     // Optional
  algo_type: "Exhaustive Astar" | "Euclidean" | "Breadth First Search" | null   // Optional
}
```

**Example:**

```json
{
  "cat": "obstacles",
  "value": {
    "obstacles": [
      {
        "id": 1,
        "x": 8,
        "y": 12,
        "d": 2
      }
    ],
    "mode": 0
  },
  "server_mode": "live",
  "algo_type": "Exhaustive Astar"
}
```

### Output Schema

#### Simulator Mode Output Schema

```javascript
{
  positions: {
    x: int,         // in cm
    y: int,         // in cm
    theta: float    // in radian
  }[]
}
```

#### Live Mode Output Schema

```javascript
{
  commands: {
    cat: "control",
    value: string,
    end_position: {
      x: int,         // in cm
      y: int,         // in cm
      theta: float    // in radian
    }
  }[]
}
```
