from shared.enums import Direction
from shared.constants import (
    OBSTACLE_WIDTH,
    ROBOT_HEIGHT,
    ROBOT_WIDTH,
    ROBOT_MIN_CAMERA_DIST
)
from shared.position import Coordinate_Vector
from math import pi

class Obstacle:
    def __init__(
        self,
        x: float,
        y: float,
        facing: Direction
        ):
        
        self.x = x
        self.y = y
        self.facing = facing
        # self.middle = (x + OBSTACLE_WIDTH / 2, y + OBSTACLE_WIDTH / 2)

    def robot_coord_vector(self) -> Coordinate_Vector:
        x = self.x
        y = self.y
        theta = None

        padding = (ROBOT_WIDTH - OBSTACLE_WIDTH) / 2

        if self.facing == Direction.NORTH:
            y += ROBOT_MIN_CAMERA_DIST + OBSTACLE_WIDTH + ROBOT_HEIGHT
            x += padding + OBSTACLE_WIDTH
            theta = -pi/2
        elif self.facing == Direction.SOUTH:
            y -= ROBOT_MIN_CAMERA_DIST + ROBOT_HEIGHT
            x -= padding
            theta = pi/2
        elif self.facing == Direction.EAST:
            y -= padding
            x += ROBOT_MIN_CAMERA_DIST + OBSTACLE_WIDTH + ROBOT_WIDTH # or is it ROBOT_HEIGHT
            theta = pi
        elif self.facing == Direction.WEST:
            y += padding + OBSTACLE_WIDTH
            x -= ROBOT_MIN_CAMERA_DIST + ROBOT_WIDTH # or is it ROBOT_HEIGHT
            theta = 0
        
        return Coordinate_Vector(x, y, theta)




