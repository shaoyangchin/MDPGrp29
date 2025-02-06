import numpy as np
from math import sin, cos
from shared.position import Coordinate_Vector
from shared.enums import Direction

_mappings = {
    '1': Direction.NORTH,
    '2': Direction.SOUTH,
    '3': Direction.EAST,
    '4': Direction.WEST
}

def calc_vector(theta: float, 
                length: float) -> np.array:
    return np.array([
        cos(theta) * length, 
        sin(theta) * length
        ])


def euclidean(
    start: "Coordinate_Vector",
    end: "Coordinate_Vector"
) ->  float:
    return ((start.y - end.y)**2 + (start.x - end.x)**2)**.5


def rotate_vector(v: np.array,
                  theta: float) -> np.array:
    return np.array([v[0]*cos(theta) - v[1]*sin(theta), v[0]*sin(theta) + v[1]*cos(theta)])