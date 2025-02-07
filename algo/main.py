from battleground.map import Map
from battleground.obstacle import Obstacle

from shared.constants import SNAP_COORD

import multiprocessing as mp

from pydantic import BaseModel
from enum import Enum
from typing import Optional

from algorithms.hamiltonian_path import HamiltonianSearch, AlgoType
from shared.utils import _mappings as Int_to_Direction_mappings
from shared.position import Coordinate_Vector
from math import pi
import time

from robot.stm_commands import convert_segments_to_commands

class AlgoInputMode(Enum):
  SIMULATOR = "simulator"
  LIVE = "Live"

class AlgoInputValueObstacle(BaseModel):
  id: int # obstacle_id
  x: int
  y: int
  d: int

class AlgoInputValue(BaseModel):
  obstacles: list[AlgoInputValueObstacle]
  mode: int

class AlgoInput(BaseModel):
  cat: str = "obstacles"
  value: AlgoInputValue
  server_mode: Optional[AlgoInputMode] = AlgoInputMode.LIVE
  algo_type: Optional[AlgoType] = AlgoType.EXHAUSTIVE_ASTAR

class AlgoOutputSimulatorPosition(BaseModel):
  x: int
  y: int
  theta: float

class AlgoOutputSimulator(BaseModel):
  positions: list[AlgoOutputSimulatorPosition]
  runtime: str

class AlgoOutputLivePosition(BaseModel):
  x: int
  y: int
  d: int

class AlgoOutputLiveCommand(BaseModel):
  cat: str = "control"
  value: str
  end_position: AlgoOutputLivePosition

class AlgoOutputLive(BaseModel):
  commands: list[AlgoOutputLiveCommand]

if __name__ == '__main__':
  mp.freeze_support() # Needed to run child processes (multiprocessing)

def _extract_obstacles_from_input(input_obstacles, algo_server_mode):
    obstacles = []

    grid_pos_to_c_pos_multiplier = SNAP_COORD
    if algo_server_mode == AlgoInputMode.LIVE:
    # Don't understand this
    # Live mode uses 10cm grid format (so need to *2 to align with algo's 5cm grid format)
        grid_pos_to_c_pos_multiplier *= 2
    
    for obstacle in input_obstacles:
      obstacles.append(Obstacle(
        x=obstacle["x"] * grid_pos_to_c_pos_multiplier,
        y=obstacle["y"] * grid_pos_to_c_pos_multiplier,
        facing=Int_to_Direction_mappings[str(obstacle["d"])]
      ))
    
    return obstacles


def main(algo_input: AlgoInput):
    algo_server_mode = algo_input["server_mode"]
    algo_task_mode = algo_input["value"]["mode"]

    obstacles = _extract_obstacles_from_input(algo_input["value"]["obstacles"], algo_server_mode)

    start_coord_vec = Coordinate_Vector(x=0, y=0, theta=pi/2)
    map = Map(obstacles=obstacles)

    algo_type = algo_input["algo_type"]
    print("Algorithm: ", algo_type)
    print("Obstacles: ", obstacles)
    print("start_coord_vec: ", start_coord_vec)
    algo = HamiltonianSearch(map=map, source=start_coord_vec, algo_type = algo_type)

    min_perm, paths = algo.search()

    if algo_server_mode == AlgoInputMode.SIMULATOR:
        simulator_algo_output = []
        for path in paths:
            for node in path:
                simulator_algo_output.append(node.snap_coord_vec)
        
            simulator_algo_output.append(Coordinate_Vector(-1, -1, -2))
            simulator_algo_output.append(Coordinate_Vector(-1, -1, -1))
        
        return simulator_algo_output

    if algo_server_mode == AlgoInputMode.LIVE:
      current_perm = 1
      stm_commands = []

      for path in paths:
        commands = convert_segments_to_commands(path)
        stm_commands.extend(commands)

        # Add SNAP1 command after each path (from one obstacle to another) (For Raspberry Pi Team to know when to scan the image)
        stm_commands.append([f"SNAP{min_perm[current_perm]}", commands[-1][1]])
        current_perm += 1 # Increment by current_perm to access the next obstacle_id
        
      
      algoOutputLiveCommands: list[AlgoOutputLiveCommand] = [] # Array of commands
      for command in stm_commands:
        algoOutputLiveCommands.append(AlgoOutputLiveCommand(
          cat="control",
          value=command[0],
          end_position=command[1]
        ))
    
      # Add FIN as the last command (For Raspberry Pi Team to know that the algorithm has ended)
      algoOutputLiveCommands.append(AlgoOutputLiveCommand(
        cat="control",
        value="FIN",
        end_position=algoOutputLiveCommands[-1].end_position
      ))

      return algoOutputLiveCommands


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

origins = [
    "http://localhost",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
  return { "message": "Hello World" }



@app.get("/algo/simulator/simple-test", tags = ["Algorithm"])
async def algo_simulator_test():
   simulator_algo_input: AlgoInput = {
      "cat": "obstacles",
      "value": {
         "obstacles": [
            {"id": 1, "x": 30, "y": 20, "d": 4}, # 5cm grid (x, y)
            {"id": 2, "x": 2, "y": 36, "d": 2} # 5cm grid (x, y)
         ],
         "mode": 0 #Task 1
      },
      "server_mode": AlgoInputMode.SIMULATOR,
      "algo_type": AlgoType.EXHAUSTIVE_ASTAR
   }

   positions = main(simulator_algo_input)

   return {"positions": positions}

@app.post("/algo/simulator", response_model=AlgoOutputSimulator, tags = ["Algorithm"])
async def algo_simulator(algo_input: AlgoInput):
   start_time = time.time()
   positions = main(algo_input.model_dump())

   runtime = time.time() - start_time

   return {"positions": positions, "runtime": "{:.4f} seconds".format(runtime) }

@app.get("/algo/live/simple-test", response_model=AlgoOutputLive, tags=["Algorithm"])
async def algo_live_test():
  """To test algo and endpoint on the server in live mode"""
  # Basic Mock Data
  live_algo_input: AlgoInput = {
    "cat": "obstacles",
    "value": {
      "obstacles": [
        { "id": 1, "x": 15, "y": 10, "d": 4 }, # 10cm grid (x, y)
        { "id": 2, "x": 1, "y": 18, "d": 2 }, # 10cm grid (x, y)
      ],
      "mode": 0 # Task 1
    },
    "server_mode": AlgoInputMode.LIVE,
    "algo_type": AlgoType.EXHAUSTIVE_ASTAR,
  }
  commands = main(live_algo_input)
  
  return { "commands": commands }

@app.post("/algo/live", response_model=AlgoOutputLive, tags=["Algorithm"])
async def algo_live(algo_input: AlgoInput):
  """Main endpoint for live mode"""
  commands = main(algo_input.model_dump())

  return { "commands": commands }