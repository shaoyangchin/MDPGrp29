from typing import List
from battleground.obstacle import Obstacle
from shared.constants import (
    MAP_HEIGHT,
    MAP_WIDTH
)
from shared.position import Coordinate_Vector
from shared.enums import Movement
import numpy as np
from shared.utils import calc_vector
from shared.constants import (
    ROBOT_HEIGHT,
    ROBOT_WIDTH,
    OBSTACLE_WIDTH,
    BUFFER,
    DIST_FWD,
    DIST_BWD,
    FL_X_BOUND,
    FL_Y_BOUND,
    FR_X_BOUND,
    FR_Y_BOUND,
    BL_X_BOUND,
    BL_Y_BOUND,
    BR_X_BOUND,
    BR_Y_BOUND,
    _EPS,
)
from math import pi

class Map:
    bounds = {
        Movement.FWD: [
            BUFFER, 
            BUFFER + ROBOT_WIDTH,
            BUFFER + DIST_FWD + ROBOT_HEIGHT,
            BUFFER
        ],
        Movement.BWD: [
            BUFFER,
            BUFFER + ROBOT_WIDTH,
            BUFFER + ROBOT_HEIGHT,
            BUFFER + DIST_BWD
        ],
        Movement.FWD_LEFT: FL_X_BOUND + FL_Y_BOUND,
        Movement.FWD_RIGHT: FR_X_BOUND + FR_Y_BOUND,
        Movement.BWD_LEFT: BL_X_BOUND + BL_Y_BOUND,
        Movement.BWD_RIGHT: BR_X_BOUND + BR_Y_BOUND
    }

    def __init__(self, obstacles: List[Obstacle]):
        self.obstacles = obstacles
    
    def _valid_map_coordinates(self, x: float, y: float):
        """To make sure that x and y are indeed valid positions in the map"""
        return (
            0 <= x <= MAP_WIDTH and
            0 <= y <= MAP_HEIGHT
        )
    
    def is_valid_robot_positions(self, vector: Coordinate_Vector, obstacles: List[Obstacle]):
        """Check if robot position is valid:
        1. Robot is within map boundaries
        2. Robot doesn't intersect with any obstacle"""
        
        # Calculate robot corners
        right_vector = calc_vector(vector.theta - pi/2, ROBOT_WIDTH)
        up_vector = calc_vector(vector.theta, ROBOT_HEIGHT)

        robot_bl_coord = np.array([vector.x, vector.y])
        robot_tl_coord = robot_bl_coord + up_vector
        robot_tr_coord = robot_tl_coord + right_vector
        robot_br_coord = robot_bl_coord + right_vector

        robot_corners = [
            robot_bl_coord,  # bottom left
            robot_tl_coord,  # top left
            robot_tr_coord,  # top right
            robot_br_coord   # bottom right
        ]

        # Check if robot is within map boundaries
        for corner in robot_corners:
            if not self._valid_map_coordinates(*corner + _EPS):
                return False

        # Check for obstacle collisions using SAT
        for obs in obstacles:
            # Get obstacle corners
            o_bl = np.array([obs.x, obs.y])
            o_tl = np.array([obs.x, obs.y + OBSTACLE_WIDTH])
            o_tr = np.array([obs.x + OBSTACLE_WIDTH, obs.y + OBSTACLE_WIDTH])
            o_br = np.array([obs.x + OBSTACLE_WIDTH, obs.y])
            
            obstacle_corners = [o_bl, o_tl, o_tr, o_br]
            
            # Check for collision using SAT
            if self._check_collision_sat(robot_corners, obstacle_corners):
                return False
                
        return True

    def _check_collision_sat(self, corners1, corners2):
        """Highly optimized SAT collision detection for rectangles"""
        # Since we're working with axis-aligned/oriented rectangles, we can optimize further
        
        # For axis-aligned rectangles (obstacles), we can use simpler and faster checks
        # Only need to generate perpendicular axes for the rotated rectangle (robot)
        axes = []
        
        # Standard axes for axis-aligned rectangle
        axes.append(np.array([1, 0]))  # X-axis
        axes.append(np.array([0, 1]))  # Y-axis
        
        # Only need unique axes from the rotated rectangle (usually robot)
        for i in range(2):
            edge = corners1[(i+1) % len(corners1)] - corners1[i]
            edge_length_squared = edge.dot(edge)
            if edge_length_squared < 1e-8:  # Avoid tiny edges
                continue
                
            # Only add if not parallel to standard axes
            if abs(abs(edge[0]) - np.sqrt(edge_length_squared)) > 1e-8 and abs(abs(edge[1]) - np.sqrt(edge_length_squared)) > 1e-8:
                perp_axis = np.array([-edge[1], edge[0]])
                axes.append(perp_axis / np.sqrt(perp_axis.dot(perp_axis)))
        
        # Fast axis test - uses vectorized operations when possible
        for axis in axes:
            # Find projections using vectorized operations
            projections1 = np.array([corner.dot(axis) for corner in corners1])
            projections2 = np.array([corner.dot(axis) for corner in corners2])
            
            min1, max1 = np.min(projections1), np.max(projections1)
            min2, max2 = np.min(projections2), np.max(projections2)
            
            # If projections don't overlap, we found a separating axis
            if max1 < min2 or max2 < min1:
                return False
        
        # No separating axis found, collision exists
        return True
    
    def blocking_obstacles(
            self,
            coord_vector: "Coordinate_Vector",
            move: "Movement"
    ) -> List["Obstacle"]:
        """
        This helps to identify obstacles that could potentially be in the path of the robot.
        """
        up_vector = calc_vector(coord_vector.theta, 1)
        right_vector = calc_vector(coord_vector.theta - pi/2, 1)

        bounds = self.bounds[move]
        start = np.array([coord_vector.x, coord_vector.y])
        tl = start + up_vector*bounds[2] - right_vector*bounds[0]
        br = start - up_vector*bounds[3] + right_vector*bounds[1]

        x_bounds = sorted([br[0], tl[0]])
        y_bounds = sorted([br[1], tl[1]])

        return list(filter(lambda o:x_bounds[0]<o.middle[0]<x_bounds[1] and y_bounds[0]<o.middle[1]<y_bounds[1], self.obstacles))