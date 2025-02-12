from pydantic import BaseModel
from .algo_output_sim_pos import AlgoOutputSimulatorPosition

class AlgoOutputSimulator(BaseModel):
  positions: list[AlgoOutputSimulatorPosition]
  runtime: str