import { AlgoTestDataInterface } from ".";
import { ObstacleDirection } from "../../schemas/obstacle";

export const Obstacle_on_board_TR: AlgoTestDataInterface = {
    obstacles: [
      {id: 1, x: 1, y: 14, d: ObstacleDirection.E},
      {id: 2, x: 5, y: 11, d: ObstacleDirection.S},
      {id: 3, x: 8, y: 5, d: ObstacleDirection.N},
      {id: 4, x: 11, y: 14, d: ObstacleDirection.E},
      {id: 5, x: 15, y: 2, d: ObstacleDirection.W},
      {id: 6, x: 16, y: 19, d: ObstacleDirection.S},
      {id: 7, x: 19, y: 9, d: ObstacleDirection.W},
    ],
  };

  export const Obstacle_on_board_BL: AlgoTestDataInterface = {
    obstacles: [
      {id: 1, x: 2, y: 18, d: ObstacleDirection.S},
      {id: 2, x: 6, y: 12, d: ObstacleDirection.N},
      {id: 3, x: 8, y: 5, d: ObstacleDirection.E},
      {id: 4, x: 15, y: 16, d: ObstacleDirection.S},
      {id: 5, x: 16, y: 1, d: ObstacleDirection.W},
        ],
  };

  export const Obstacle_on_board_BR: AlgoTestDataInterface = {
    obstacles: [
        {id: 1, x: 1, y: 18, d: ObstacleDirection.S},
        {id: 2, x: 6, y: 12, d: ObstacleDirection.N},
        {id: 3, x: 10, y: 7, d: ObstacleDirection.E},
        {id: 4, x: 15, y: 16, d: ObstacleDirection.S},
        {id: 5, x: 19, y: 9, d: ObstacleDirection.W},
        {id: 6, x: 13, y: 2, d: ObstacleDirection.W},
    ],
  };