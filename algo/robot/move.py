from math import pi
import numpy as np

from shared.utils import calc_vector
from shared.position import Coordinate_Vector
from shared.constants import (
    DIST_FWD,
    DIST_BWD,
    DIST_FL,
    DIST_FR,
    DIST_BL,
    DIST_BR
)

def move(vector: "Coordinate_Vector", direction: np.array, theta_adjustment: float = 0) -> "Coordinate_Vector":
    """
    Moves the vector in the specified direction and adjusts its theta.

    Args:
        vector (Coordinate_Vector): The original vector.
        direction (np.array): The direction vector to move.
        theta_adjustment (float, optional): The adjustment to the theta. Defaults to 0.

    Returns:
        Coordinate_Vector: The new vector after moving.
    """
    vector_copy = vector.copy()
    vector_copy.add(direction)
    vector_copy.theta += theta_adjustment
    return vector_copy

def fwd(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    """ 
    Moves the vector forward.
    """
    direction_vector = calc_vector(vector.theta, DIST_FWD)
    return move(vector, direction_vector)
    

def bwd(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    """
    Moves the vector backward.
    """
    direction_vector = calc_vector(vector.theta + pi, DIST_BWD)
    return move(vector, direction_vector)

def fwd_left(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    """
    Moves the vector forward and left.
    """
    left_vector = calc_vector(vector.theta + pi/2, DIST_FL[0]) # originally, it was put as -pi/2, but the distance there was negative, so have put pi/2 here and put the distance as positive.
    fwd_vector = calc_vector(vector.theta, DIST_FL[1])
    overall_vector = left_vector + fwd_vector
    return move(vector, overall_vector, pi/2)

def fwd_right(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    """
    Moves the vector forward and right.
    """
    right_vector = calc_vector(vector.theta - pi/2, DIST_FR[0])
    fwd_vector = calc_vector(vector.theta, DIST_FR[1])

    overall_vector = right_vector + fwd_vector
    return move(vector, overall_vector, -pi/2)

def bwd_left(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    """
    Moves the vector backward and left.
    """
    left_vector = calc_vector(vector.theta + pi/2, DIST_BL[0])
    bwd_vector = calc_vector(vector.theta - pi, DIST_BL[1])

    overall_vector = left_vector + bwd_vector
    return move(vector, overall_vector, -pi/2)

def bwd_right(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    """
    Moves the vector backward and right.
    """
    right_vector = calc_vector(vector.theta - pi/2, DIST_BR[0])
    bwd_vector = calc_vector(vector.theta - pi, DIST_BR[1])

    overall_vector = right_vector + bwd_vector
    return move(vector, overall_vector, pi/2)