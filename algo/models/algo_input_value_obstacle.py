from pydantic import BaseModel

class AlgoInputValueObstacle(BaseModel):
  id: int # obstacle_id
  x: int
  y: int
  d: int