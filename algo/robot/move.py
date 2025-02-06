from math import pi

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

def fwd(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    vector_copy = vector.copy()
    vector_copy.add(calc_vector(vector.theta, DIST_FWD))
    return vector_copy

def bwd(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    vector_copy = vector.copy()
    vector_copy.add(calc_vector(vector.theta + pi, DIST_BWD))
    return vector_copy

def fwd_left(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    left_vector = calc_vector(vector.theta + pi/2, DIST_FL[0]) # originally, it was put as -pi/2, but the distance there was negative, so have put pi/2 here and put the distance as positive.
    fwd_vector = calc_vector(vector.theta, DIST_FL[1])

    vector_copy = vector.copy()
    vector_copy.add(left_vector + fwd_vector)

    vector_copy.theta += pi/2
    return vector_copy

def fwd_right(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    right_vector = calc_vector(vector.theta - pi/2, DIST_FR[0])
    fwd_vector = calc_vector(vector.theta, DIST_FR[1])

    vector_copy = vector.copy()
    vector_copy.add(right_vector + fwd_vector)

    vector_copy.theta -= pi/2
    return vector_copy

def bwd_left(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    left_vector = calc_vector(vector.theta + pi/2, DIST_BL[0])
    bwd_vector = calc_vector(vector.theta - pi, DIST_BL[1])

    vector_copy = vector.copy()
    vector_copy.add(left_vector + bwd_vector)

    vector_copy.theta -= pi/2

    return vector_copy


def bwd_right(vector: "Coordinate_Vector") -> "Coordinate_Vector":
    right_vector = calc_vector(vector.theta - pi/2, DIST_BR[0])
    bwd_vector = calc_vector(vector.theta - pi, DIST_BR[1])

    vector_copy = vector.copy()
    vector_copy.add(right_vector + bwd_vector)

    vector_copy.theta += pi/2

    return vector_copy