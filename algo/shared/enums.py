from enum import Enum
from shared.constants import (
    DIST_FWD,
    DIST_BWD,
    DIST_FL,
    DIST_FR,
    DIST_BL,
    DIST_BR
)
from robot.move import (
    fwd,
    bwd,
    fwd_left,
    fwd_right,
    bwd_left,
    bwd_right
)

class Direction(Enum):
    """Enumeration object for obstacle's image directions"""
    NORTH = 1
    SOUTH = 2
    EAST = 3
    WEST = 4

class Movement(Enum):
    """Enumeration for object's movement"""
    FWD = 1
    BWD = 2
    FWD_LEFT = 3
    FWD_RIGHT = 4
    BWD_LEFT = 5
    BWD_RIGHT = 6

class Move(Enum):
    FWD = (1, 0, DIST_FWD, Movement.FWD, fwd)
    FWD_LEFT = (1, -1, DIST_FL[2], Movement.FWD_LEFT, fwd_left)
    FWD_RIGHT = (1, 1, DIST_FR[2], Movement.FWD_RIGHT, fwd_right)
    BWD = (-1, 0, DIST_BWD, Movement.BWD, bwd)
    BWD_LEFT = (-1, -1, DIST_BL[2], Movement.BWD_LEFT, bwd_left)
    BWD_RIGHT = (-1, 1, DIST_BR[2], Movement.BWD_RIGHT, bwd_right)

    def __init__(self, v, s, d, movement, func):
        self.v = v
        self.s = s
        self.d = d
        self.movement = movement
        self.func = func

class Path(Enum):
    """Dubins path type"""
    LSL = 1
    LSR = 2
    RSL = 3
    RSR = 4
    LRL = 5
    RLR = 6

class TurnDirection(Enum):
    """Clockwise or anticlockwise"""
    CLOCKWISE = 0
    ANTICLOCKWISE = 1