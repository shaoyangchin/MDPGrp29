from pydantic import BaseModel
from typing import Optional
from .algo_input_mode import AlgoInputMode
from .algo_input_value import AlgoInputValue
from algorithms.hamiltonian_path import AlgoType

class AlgoInput(BaseModel):
  cat: str = "obstacles"
  value: AlgoInputValue
  server_mode: Optional[AlgoInputMode] = AlgoInputMode.LIVE
  algo_type: Optional[AlgoType] = AlgoType.EXHAUSTIVE_ASTAR