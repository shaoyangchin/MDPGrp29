from math import pi
import pytest
from shared.position import Coordinate_Vector
from shared.enums import Movement
from battleground.map import Map
from battleground.obstacle import Obstacle
from algorithms.helper.path_validation import has_collision

def test_straight_collision():
    # Robot at (0,0) facing east, obstacle at (40,0)
    robot = Coordinate_Vector(0, 0, 0)
    obstacle = Obstacle(40, 0, 1)  # Direction doesn't matter for collision
    map_obj = Map([obstacle])
    
    # Should detect collision when moving forward
    assert has_collision(robot, Movement.FWD, map_obj)

def test_turning_collision():
    # Robot at (0,0) facing east, obstacle at (20,20)
    robot = Coordinate_Vector(0, 0, 0)
    obstacle = Obstacle(20, 20, 1)
    map_obj = Map([obstacle])
    
    # Should detect collision during right turn
    assert has_collision(robot, Movement.FWD_RIGHT, map_obj)

def test_boundary_collision():
    # Robot near map edge
    robot = Coordinate_Vector(180, 180, 0)
    map_obj = Map([])
    
    # Should detect collision with boundary
    assert has_collision(robot, Movement.FWD, map_obj)

def test_angled_collision():
    # Robot at (0,0) facing 45 degrees
    robot = Coordinate_Vector(0, 0, pi/4)
    obstacle = Obstacle(30, 30, 1)
    map_obj = Map([obstacle])
    
    # Should detect collision when moving forward at angle
    assert has_collision(robot, Movement.FWD, map_obj)