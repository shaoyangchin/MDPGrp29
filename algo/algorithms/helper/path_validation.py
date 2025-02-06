from math import pi
import numpy as np
from shared.position import Coordinate_Vector
from shared.enums import Movement
from battleground.map import Map
from shared.constants import (
    WPS_FL,
    WPS_FR,
    WPS_BL,
    WPS_BR,
    DIST_FWD
)
from shared.utils import calc_vector

def has_collision(
        start: "Coordinate_Vector",
        movement: "Movement",
        map: "Map"
) -> bool:
        obstacle_list = map.blocking_obstacles(start, movement)

        if movement == Movement.FWD_LEFT:
                wps = WPS_FL
        elif movement == Movement.BWD_RIGHT:
                wps = WPS_BL
        elif movement == Movement.FWD_RIGHT:
                wps = WPS_FR
        elif movement == Movement.BWD_RIGHT:
                wps = WPS_BR
        else:
                v = calc_vector(start.theta, DIST_FWD)
                start_copy = start.copy()
                if movement == Movement.BWD:
                        v *= -1
                start_copy.add(v)
                return not map.is_valid_robot_positions(start_copy, obstacle_list)
        
        coord_start = np.array([start.x, start.y])
        up_vector = calc_vector(start.theta - pi/2, 1)
        right_vector = calc_vector(start.theta, 1)

        for wp in wps:
                coord_vector = Coordinate_Vector(*(coord_start + wp[0]*up_vector + wp[1]*right_vector), (start.theta + wp[2]) % (2*pi))
                if not map.is_valid_robot_positions(coord_vector, obstacle_list):
                        return True
        return False