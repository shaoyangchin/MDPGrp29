from pydantic import BaseModel
from .algo_input_value_obstacle import AlgoInputValueObstacle

class AlgoInputValue(BaseModel):
  obstacles: list[AlgoInputValueObstacle]
  mode: int