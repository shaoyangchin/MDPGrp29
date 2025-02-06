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
        """In this function we are checking 2 things
        1. whether the robot's coordinates are within the map
        2. whether the robot's coordinates do not intersect with the potentially blocking obstacles"""
        
        right_vector = calc_vector(vector.theta - pi/2, ROBOT_WIDTH)
        up_vector = calc_vector(vector.theta , ROBOT_HEIGHT)

        robot_bl_coord = np.array([vector.x, vector.y])
        robot_tl_coord = robot_bl_coord + up_vector
        robot_tr_coord = robot_tl_coord + right_vector
        robot_br_coord = robot_bl_coord + right_vector

        robot_edges = [
            (robot_bl_coord, robot_tl_coord), # left edge
            (robot_tl_coord, robot_tr_coord), # top edge
            (robot_br_coord, robot_tr_coord), # right edge
            (robot_bl_coord, robot_br_coord) # bottom edge
        ]

        robot_corners = [
            robot_bl_coord, # bottom left coord
            robot_tl_coord, # top left coord
            robot_tr_coord, # top right coord
            robot_br_coord # bottom right coord
        ]

        ### 1. whether the robot's coordinates are within the map

        if not (
            self._valid_map_coordinates(*robot_bl_coord)
            and self._valid_map_coordinates(*robot_tl_coord)
            and self._valid_map_coordinates(*robot_tr_coord)
            and self._valid_map_coordinates(*robot_br_coord)
        ):
            return False
    

        ### 2. whether the robot's coordinates do not intersect with the obstacles

        for obs in obstacles:
            o_b_y_coord = obs.y # Bottom y coordinate
            o_t_y_coord = obs.y + OBSTACLE_WIDTH # Top y coordinate
            o_l_x_coord = obs.x # Left x coordinate
            o_r_x_coord = obs.x + OBSTACLE_WIDTH # Right x coordinate
            print("Coordinates of the obstacle")
            print("Top y coordinate: ", o_t_y_coord)
            print("Bottom y coordinate: ", o_b_y_coord)
            print("Left x coordinate: ",  o_l_x_coord)
            print("Right x coordinate: ", o_r_x_coord)

            print("Robot corners")
            print(robot_corners)

            for robot_corner_x, robot_corner_y in robot_corners:
                if o_l_x_coord <= robot_corner_x <= o_r_x_coord and o_b_y_coord <= robot_corner_y <= o_t_y_coord:
                    return False
            
            i = 0

            for obstacle_corner_x, obstacle_corner_y in (
                (o_l_x_coord, o_b_y_coord), # obstacle's bottom left coord
                (o_l_x_coord, o_t_y_coord), # obstacle's top left coord
                (o_r_x_coord, o_t_y_coord), # obstacle's top right coord
                (o_r_x_coord, o_b_y_coord) # obstacle's bottom right coord
            ):
                i += 1
                print(i, "th iteration")
                inside = False
                for robot_edge in robot_edges:
                    A, B = robot_edge[0], robot_edge[1]

                    if A[1] > B[1]:
                        A, B = B, A
                    
                    if (obstacle_corner_y == A[1] or obstacle_corner_y == B[1]):
                        obstacle_corner_y += _EPS

                    if (obstacle_corner_y > B[1] or obstacle_corner_y < A[1] or obstacle_corner_x > max(A[0], B[0])):
                        # The horizontal ray does not intersect with the edge
                        continue

                    if obstacle_corner_x < min(A[0], B[0]): # The ray intersects with the edge
                        inside = not inside
                        continue

                    try:
                        robot_edge_gradient = (B[1] - A[1]) / (B[0] - A[0])
                    except ZeroDivisionError:
                        robot_edge_gradient = float('inf')
                    
                    try:
                        obstacle_corner_to_robot_bottom_gradient = (obstacle_corner_y - A[0]) / (obstacle_corner_x - A[0])
                    except ZeroDivisionError:
                        obstacle_corner_to_robot_bottom_gradient = float('inf')
                    
                    if obstacle_corner_to_robot_bottom_gradient >= robot_edge_gradient:
                        # The ray intersects with the edge
                        inside = not inside
                        continue
                if inside:
                    print(i, "th corner found to be inside the polygon")
                    return False
            return not inside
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