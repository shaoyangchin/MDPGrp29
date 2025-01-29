import numpy as np
from typing import Tuple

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


    def copy(self) -> "Coordinate_Vector":
        return Coordinate_Vector(self.x, self.y, self.theta)
    
    def add(self, vector: np.array):
        self.x += vector[0]
        self.y += vector[1]

    def to_tuple(self) -> Tuple[float, float, float]:
        return self.x, self.y, self.theta