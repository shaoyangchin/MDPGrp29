from math import pi
import numpy as np
import unittest
from battleground.map import Map
from shared.position import Coordinate_Vector
from battleground.map import Obstacle
from shared.enums import Direction


class TestMap(unittest.TestCase):
    def setUp(self):
        """Set up a map instance before each test."""
        self.map = Map([])  # Initialize map without obstacles
    
    def test_within_bounds(self):
        """Test if positions are correctly checked within map boundaries."""
        self.assertTrue(self.map._valid_map_coordinates(10,10))
        self.assertFalse(self.map._valid_map_coordinates(-5,10))
        self.assertFalse(self.map._valid_map_coordinates(205,10))
        self.assertFalse(self.map._valid_map_coordinates(10,-5))
        self.assertFalse(self.map._valid_map_coordinates(10,205))

    def test_is_valid_robot_positions(self):
        """Test if the map correctly validates positions."""
        
        # Without obstacles
        coord_vector = Coordinate_Vector(10,10,pi/2)
        # self.assertTrue(self.map.is_valid_robot_positions(coord_vector, []))

        # Robot positioned right on the obstacle
        obs_1= Obstacle(25,25,Direction.NORTH)
        self.assertFalse(self.map.is_valid_robot_positions(coord_vector, [obs_1]))
        
        # TODO: Write more test cases
        #   1. Robot positioned away from the obstacle, assertTrue for the test case
        # Maybe can edit the function such that the robot does not position itself too close to the obstacle.
    
    def test_blocking_obstacles(self):
        """Test if it is able to detect cases where there are obstacles obstructing the movement of the robot."""
        