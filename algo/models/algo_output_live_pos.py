from pydantic import BaseModel

class AlgoOutputLivePosition(BaseModel):
  x: int
  y: int
  d: int