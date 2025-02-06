import numpy as np
from shared.position import Coordinate_Vector
from battleground.map import Map
from shared.enums import Path, TurnDirection
from shared.enums import Movement
from typing import List
from algorithms.helper.path_validation import has_collision
from shared.utils import calc_vector, rotate_vector
from math import pi, atan2, acos
from shared.constants import (
    ROBOT_TURNING_RADIUS
)

class DubinsPathParams:
    def __init__(
            self,
            type: "Path",
            p1: np.array,
            p2: np.array,
            pt1: np.array,
            pt2: np.array,
            arc1: float,
            s: float, # straight line distance
            arc2: float
    ):
        self.type = type
        self.p1 = p1
        self.p2 = p2
        self.pt1 = pt1
        self.pt2 = pt2
        self.arc1 = arc1
        self.s = s
        self.arc2 = arc2
        self.len = arc1 + s + arc2


class DubinsPath:
    def shortest_path(
            self,
            start: "Coordinate_Vector",
            end: "Coordinate_Vector",
            map: "Map"
    ) -> "Path | None":
        
        min_path = None
        min_len = float('inf')

        for path in self._find_paths(start, end):
            if path.type == Path.LSL:
                dirs = Movement.FWD_LEFT, Movement.FWD_LEFT
            elif path.type == Path.LSR:
                dirs = Movement.FWD_LEFT, Movement.FWD_RIGHT
            elif path.type == Path.RSR:
                dirs = Movement.FWD_RIGHT, Movement.FWD_RIGHT
            elif path.type == Path.RSL:
                dirs = Movement.FWD_RIGHT, Movement.FWD_LEFT
            else:
                continue
        
        # TODO: Continue writing this function


    def _find_paths(
            self,
            start: "Coordinate_Vector",
            end: "Coordinate_Vector"
    ) -> List["DubinsPathParams"]:
        
        self.start_coord = np.array([start.x, start.y])
        self.end_coord = np.array([end.x, end.y])

        self.start_left_centre = calc_vector(start.theta + pi/2, ROBOT_TURNING_RADIUS)
        self.end_left_centre = calc_vector(end.theta + pi/2, ROBOT_TURNING_RADIUS)
        self.start_right_centre = -self.start_left_centre
        self.end_right_centre = -self.end_left_centre

        solns = [self._LSL(), self._RSR(), self._LSR(), self._RSL()]

        return solns

    def _directional_theta(
            self,
            v1: np.array,
            v2: np.array,
            direction: "TurnDirection"
    ) -> float:
        theta = atan2(*v1) - atan2(*v2)

        if theta < 0 and direction == TurnDirection.ANTICLOCKWISE:
            theta += 2 * pi
        elif theta > 0 and direction == TurnDirection.CLOCKWISE:
            theta -= 2 * pi
        
        return theta

    def _arc_len(
            self,
            theta: float
    ) -> float:
        return ROBOT_TURNING_RADIUS * abs(theta)

    def _LSL(self)-> DubinsPathParams:
        p2 = self.end_coord + self.end_left_centre
        p1 = self.start_coord + self.start_left_centre
        v1 = p2 - p1
        l = np.linalg.norm(v1)
        # Note: This v2 is the reverse of the vector from the counterwise rotation of v1 by pi/2
        # Counterwise rotation by pi/2: (x,y) -> (-y,x). Reversing this: (-y,x) -> (y,-x)
        v2 = np.array([v1[1], -v1[0]])
        p1_pt1 = ROBOT_TURNING_RADIUS / l * v2
        p2_pt2 = p1_pt1

        pt1 = p1 + p1_pt1
        pt2 = p2 + p2_pt2

        theta1 = self._directional_theta(-self.start_left_centre, p1_pt1, TurnDirection.ANTICLOCKWISE)
        theta2 = self._directional_theta(p2_pt2, -self.end_left_centre, TurnDirection.ANTICLOCKWISE)

        arc1 = self._arc_len(theta1)
        arc2 = self._arc_len(theta2)

        return DubinsPathParams(
            Path.LSL,
            p1,
            p2,
            pt1,
            pt2,
            arc1,
            l,
            arc2
        )

    def _RSR(self)-> DubinsPathParams:
        p2 = self.end_coord + self.end_right_centre
        p1 = self.start_coord + self.start_right_centre
        v1 = p2 - p1
        l = np.linalg.norm(v1)
        # This v2 is the vector from the counterwise rotation of v1 by pi/2
        v2 = np.array([-v1[1], v1[0]])
        p1_pt1 = ROBOT_TURNING_RADIUS / l * v2
        p2_pt2 = p1_pt1

        pt1 = p1 + p1_pt1
        pt2 = p2 + p2_pt2

        theta1 = self._directional_theta(-self.start_right_centre, p1_pt1, TurnDirection.CLOCKWISE)
        theta2 = self._directional_theta(p2_pt2, -self.end_right_centre, TurnDirection.CLOCKWISE)

        arc1 = self._arc_len(theta1)
        arc2 = self._arc_len(theta2)

        return DubinsPathParams(
            Path.RSR,
            p1,
            p2,
            pt1,
            pt2,
            arc1,
            l,
            arc2   
        )

    def _LSR(self)-> DubinsPathParams:
        p2 = self.end_coord + self.end_right_centre
        p1 = self.start_coord + self.start_left_centre
        v1 = p2 - p1
        d = np.linalg.norm(v1)
        l = (d**2 - (2*ROBOT_TURNING_RADIUS)**2)**0.5

        phi = acos(2*ROBOT_TURNING_RADIUS/d)
        p1_pt1 = ROBOT_TURNING_RADIUS / d * rotate_vector(v1, -phi)
        p2_pt2 = -p1_pt1
        # p2_pt2 = ROBOT_TURNING_RADIUS / d * rotate_vector(-v1, -phi)
                
        pt1 = p1 + p1_pt1
        pt2 = p2 + p2_pt2

        theta1 = self._directional_theta(-self.start_left_centre, p1_pt1, TurnDirection.ANTICLOCKWISE)
        theta2 = self._directional_theta(p2_pt2, -self.end_right_centre, TurnDirection.CLOCKWISE)

        arc1 = self._arc_len(theta1)
        arc2 = self._arc_len(theta2)

        return DubinsPathParams(
            Path.RSL,
            p1,
            p2,
            pt1,
            pt2,
            arc1,
            l,
            arc2,
        )

    def _RSL(self)-> DubinsPathParams:
        p2 = self.end_coord + self.end_left_centre
        p1 = self.start_coord + self.start_right_centre
        v1 = p2 - p1
        d = np.linalg.norm(v1)
        l = (d**2 - (2*ROBOT_TURNING_RADIUS)**2)**0.5

        phi = acos(2*ROBOT_TURNING_RADIUS/d)
        p1_pt1 = ROBOT_TURNING_RADIUS / d * rotate_vector(v1, phi)
        p2_pt2 = ROBOT_TURNING_RADIUS / d * rotate_vector(-v1, phi)
        # p2_pt2 = -p1_pt1

        pt1 =  p1 + p1_pt1
        pt2 = p2 + p2_pt2

        theta1 = self._directional_theta(-self.start_right_centre, p1_pt1, TurnDirection.CLOCKWISE)
        theta2 = self._directional_theta(p2_pt2, -self.end_left_centre, TurnDirection.ANTICLOCKWISE)

        arc1 = self._arc_len(theta1)
        arc2 = self._arc_len(theta2)

        return (
            Path.RSL,
            p1,
            p2,
            pt1,
            pt2,
            arc1,
            l,
            arc2,
        )