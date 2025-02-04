import math
from enum import Enum
from typing import Tuple


def rad_to_deg(rad):
    """
    Converts radians to degrees.
    """
    return 180 * rad / math.pi


def deg_to_rad(deg):
    """
    Converts degrees to radians.
    """
    return math.pi * deg / 180


class Direction(Enum):
    """
    Represents a direction in the environment.
    """

    E = deg_to_rad(0)
    N = deg_to_rad(90)
    W = deg_to_rad(180)
    S = deg_to_rad(270)


class Position:
    """
    Represents a position in the environment.
    """

    def __init__(self, x: float, y: float, theta: float):
        self.x = x
        self.y = y
        self.theta = theta

    def __repr__(self):
        return f"Position(x={self.x}, y={self.y}, theta={self.theta})"


class Obstacle:
    """
    Represents an obstacle in the environment.
    """

    def __init__(self, x: float, y: float, direction: Direction, index: int) -> None:
        self.x = x
        self.y = y
        self.width = 10
        self.height = 10
        self.direction = direction
        self.index = index

    def __repr__(self) -> str:
        return f"Obstacle(position={(self.x, self.y)}, direction={self.direction.name}, index={self.index})"


class Goal(Position):
    """
    Represents a goal in the environment.
    """

    def __init__(self, x: float, y: float, theta: float, obstacle: Obstacle):
        super().__init__(x, y, theta)
        self.obstacle = obstacle

    def __repr__(self):
        return f"Goal(x={self.x}, y={self.y}, theta={self.theta}), obstacle={self.obstacle.index}"


def to_rs_pose(position: Position) -> Tuple[float, float, float]:
    """
    Converts a Position object to a tuple of (x, y, theta).
    """
    return position.x, position.y, position.theta


def from_rs_pose(pose: Tuple[float, float, float]) -> Position:
    """
    Converts a tuple of (x, y, theta) to a Position object.
    """
    return Position(pose[0], pose[1], pose[2])
