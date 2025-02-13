import numpy as np
from typing import Tuple
from shared.constants import(
    SNAP_COORD,
    SNAP_THETA
)
from math import pi

class Coordinate_Vector:
    def __init__(
        self,
        x: float,
        y: float,
        theta: float
    ):
        self.x = x
        self.y = y
        self.theta = theta

    def snap(
        self,
    ) -> "Coordinate_Vector":
        x = int(round(self.x / SNAP_COORD) * SNAP_COORD)
        y = int(round(self.y / SNAP_COORD) * SNAP_COORD)
        theta = round(self.theta % (2*pi) / pi * 180 / SNAP_THETA) * SNAP_THETA / 180 * pi

        return Coordinate_Vector(x, y, theta)


    def copy(self) -> "Coordinate_Vector":
        return Coordinate_Vector(self.x, self.y, self.theta)
    
    def add(self, vector: np.array):
        self.x += vector[0]
        self.y += vector[1]

    def to_tuple(self) -> Tuple[float, float, float]:
        return self.x, self.y, self.theta
    
    def __str__(self) -> str:
        return f'(x:{self.x:6.2f}, y:{self.y:6.2f}, θ:{self.theta:6.2f})'