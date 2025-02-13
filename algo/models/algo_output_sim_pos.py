from pydantic import BaseModel

class AlgoOutputSimulatorPosition(BaseModel):
  x: int
  y: int
  theta: float