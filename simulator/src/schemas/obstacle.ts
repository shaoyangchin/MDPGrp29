/** The direction an Obstacle's image is facing */
export enum ObstacleDirection {
  N = 0,
  S = 2,
  E = 1,
  W = 3,
}

/** Obstacle with it's (x, y) co-ordinates, image face direction, and id */
export interface Obstacle {
  id: number; // obstacle_id
  x: number; // grid format
  y: number; // grid format
  d: ObstacleDirection; // obstacle face direction
}

export const ObstacleDirectionStringMapping = {
  [ObstacleDirection.N]: "North",
  [ObstacleDirection.S]: "South",
  [ObstacleDirection.E]: "East",
  [ObstacleDirection.W]: "West",
};
