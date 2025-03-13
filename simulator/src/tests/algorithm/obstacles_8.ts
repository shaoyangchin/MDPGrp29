import { AlgoTestDataInterface } from ".";
import { Obstacle, ObstacleDirection } from "../../schemas/obstacle";

const obstacles: Obstacle[] = [
    {id: 6, x: 13, y: 0, d: ObstacleDirection.N}, 
    {id: 7, x: 19, y: 3, d: ObstacleDirection.W}, 
    {id: 5, x: 8, y: 6, d: ObstacleDirection.N}, 
    {id: 4, x: 12, y: 10, d: ObstacleDirection.W}, 
    {id: 1, x: 2, y: 11, d: ObstacleDirection.S}, 
    {id: 8, x: 17, y: 14, d: ObstacleDirection.N}, 
    {id: 3, x: 10, y: 18, d: ObstacleDirection.S}, 
    {id: 2, x: 2, y: 19, d: ObstacleDirection.S}
];

export const PYP_8_obstacles_1_250312: AlgoTestDataInterface = {
  obstacles: obstacles,
};