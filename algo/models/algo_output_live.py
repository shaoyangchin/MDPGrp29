from pydantic import BaseModel
from .algo_output_live_cmd import AlgoOutputLiveCommand

class AlgoOutputLive(BaseModel):
  commands: list[AlgoOutputLiveCommand]
  obstacle_id_list: list