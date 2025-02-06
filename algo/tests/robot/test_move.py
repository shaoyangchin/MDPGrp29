import pytest
from math import pi
from shared.constants import (
    DIST_BR, 
    DIST_BL, 
    DIST_BWD, 
    DIST_FL,
    DIST_FR, 
    DIST_FWD
)
from shared.position import Coordinate_Vector
from robot.move import *

@pytest.fixture
def src():
    return [5,5,pi/2]

def test_move_fwd(src):
    src = Coordinate_Vector(*src)
    dst = fwd(src)
    assert dst.x == src.x
    assert dst.y == src.y + DIST_FWD
    assert dst.theta == src.theta

def test_move_bwd(src):
    src = Coordinate_Vector(*src)
    dst = bwd(src)
    assert round(dst.x,2) == src.x
    assert round(dst.y,2) == src.y - DIST_BWD
    assert dst.theta == src.theta

def test_move_fwd_left(src):
    src = Coordinate_Vector(*src)
    dst = fwd_left(src)
    assert round(dst.x, 2) == round(src.x - DIST_FL[0], 2)
    assert round(dst.y, 2) == round(src.y + DIST_FL[1], 2)
    assert dst.theta == src.theta + pi/2

def test_move_fwd_right(src):
    src = Coordinate_Vector(*src)
    dst = fwd_right(src)
    assert round(dst.x, 2) == round(src.x + DIST_FR[0], 2)
    assert round(dst.y, 2) == round(src.y + DIST_FR[1], 2)
    assert round(dst.theta, 2) == src.theta - pi/2

def test_move_bwd_left(src):
    src = Coordinate_Vector(*src)
    dst = bwd_left(src)
    
    assert round(dst.x, 2) == round(src.x - DIST_BL[0], 2)
    assert round(dst.y, 2) == round(src.y - DIST_BL[1], 2)
    assert round(dst.theta, 2) == src.theta - pi/2

def test_move_bwd_right(src):
    src = Coordinate_Vector(*src)
    dst = bwd_right(src)

    assert round(dst.x, 2) == round(src.x + DIST_BR[0], 2)
    assert round(dst.y, 2) == round(src.y - DIST_BR[1], 2)
    assert dst.theta == src.theta + pi/2