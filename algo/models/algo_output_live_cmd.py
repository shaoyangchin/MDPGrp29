from pydantic import BaseModel
from .algo_output_live_pos import AlgoOutputLivePosition

class AlgoOutputLiveCommand(BaseModel):
  cat: str = "control"
  value: str
  end_position: AlgoOutputLivePosition