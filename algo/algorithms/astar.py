from math import pi
import numpy as np

from typing import List, Optional

from battleground.map import Map

from shared.enums import Movement
from shared.position import Coordinate_Vector
from shared.utils import calc_vector, euclidean
from algorithms.helper.node import Node
from algorithms.helper.path_validation import has_collision

from robot.move import (
    fwd,
    bwd,
    fwd_left,
    fwd_right,
    bwd_left,
    bwd_right
)

from shared.constants import (
    DIST_FWD,
    DIST_BWD,
    DIST_FL,
    DIST_FR,
    DIST_BL,
    DIST_BR,
    MAX_X_ERR,
    MAX_Y_ERR,
    MAP_HEIGHT,
    MAP_WIDTH,
    MAX_THETA_ERR
)
import logging
from heapdict import heapdict

logger = logging.getLogger('ASTAR')

class AStar:
    def __init__(
            self,
            mp: "Map"
    ):
        # TODO: perhaps can change the data structure here
        #  self.moves: (v, s, d, Movement, movement function)
        # v- prev motion's vertical direction
        # s- prev motion's horizontal direction
        # d- prev motion's movement

        # self.moves: (v, s, d, Movement, movement function); See `Node` __init__ for definitions of the respective variables
        self.moves = (
            ( 1,  0, DIST_FWD,    Movement.FWD,       fwd),
            ( 1, -1, DIST_FL[2], Movement.FWD_LEFT,  fwd_left),
            ( 1,  1, DIST_FR[2], Movement.FWD_RIGHT, fwd_right),
            (-1,  0, DIST_BWD,    Movement.BWD,       bwd),
            (-1, -1, DIST_BL[2], Movement.BWD_LEFT,  bwd_left),
            (-1,  1, DIST_BR[2], Movement.BWD_RIGHT, bwd_right),
        )

        self.map = mp
        self.end = None
        self.x_bounds = None
        self.y_bounds = None

    def _goal(
            self,
            coord_vec: "Coordinate_Vector"
    ) -> bool:
        
        
        # TODO: Have a buffer so that the coordinates and angle does not have to be exact.

        # The coord_vector has to be exact
        # if self.end.x == coord_vec.x and \
        # self.end.y == coord_vec.y and \
        # self.end.theta == coord_vec.theta:
        #     return True
        
        # return False

        if self.x_bounds[0] <= coord_vec.x <= self.x_bounds[1] and \
           self.y_bounds[0] <= coord_vec.y <= self.y_bounds[1] and \
           abs(self.end.theta - coord_vec.theta) % (2*pi) <= MAX_THETA_ERR:
            return True
        return False

    def _expand(
        self,
        node: "Node",
    ):
        start = node.coord_vec

        for v, s, d, mv, f in self.moves:
            next_coord_vec = f(start)
            
            # Check if the entire path between start and next_coord_vec is collision-free
            if has_collision(start, mv, self.map):
                continue
                
            next_tup = next_coord_vec.snap().to_tuple()
            if next_tup in self.closed:
                continue

            # Additional validation for the final position
            if not self.map.is_valid_robot_positions(next_coord_vec, self.map.obstacles):
                continue
            
            # TODO: Penalty system
            # can add a penalty here if there is a change in direction to the robot movement (robot changes its movement vertically or horizontally)
            penalty = 0

            # if change in forward backward direction, add stronger penalty
            if v != node.v:
                penalty += 30
            
            # if change in steering direction, add weaker penalty
            if s != node.s:
                penalty += 10

            next_node = Node(next_coord_vec.snap(), next_coord_vec, node.g + penalty + d, euclidean(next_coord_vec, self.end), node, v, s, d)

            # Simplified logic using heapdict
            if next_tup not in self.open or self.open[next_tup].f > next_node.f:
                self.open[next_tup] = next_node

    def _set_bounds(self):
        vv = calc_vector(self.end.theta, 1)
        vh = calc_vector(self.end.theta - pi/2, 1)

        end = np.array([self.end.x, self.end.y])
        _TR = end + vh * MAX_X_ERR[1] + vv * MAX_Y_ERR[0]
        _BL = end - vh * MAX_X_ERR[0] - vv * MAX_Y_ERR[1]
        
        self.x_bounds = sorted([_TR[0], _BL[0]])
        self.y_bounds = sorted([_TR[1], _BL[1]])

        # Ensure that the range of the x_bounds and y_bounds are within the MAP DIMENSIONS [0, 200]
        self.x_bounds = [max(0, self.x_bounds[0]), min(self.x_bounds[1], MAP_WIDTH)]
        self.y_bounds = [max(0, self.y_bounds[0]), min(self.y_bounds[1], MAP_HEIGHT)]

    def search(
            self,
            start: "Coordinate_Vector",
            end: "Coordinate_Vector"
    ) -> List["Node"]:

        self.end = end
        end_node = Node(end, end, 0, 0)
        start_node = Node(start.snap(), start, 0, 0)
        
        # Initialize heapdict instead of list and dictionary
        self.open = heapdict()
        self.open[start_node.snap_coord_vec.to_tuple()] = start_node
        self.closed = []
        
        logger.info(f'Start search from {start} to {end}')
        # print(f'Start search from {start} to {end}')

        self._set_bounds()

        while self.open:
            # Use heapdict's popitem() instead of heapq.heappop()
            tup, node = self.open.popitem()

            logger.debug(f'{node} {node.parent}')

            if self._goal(node.coord_vec):
                logger.info(f'Found goal {end_node}')
                # print(f'Found goal {end_node}')
                return self._reconstruct(node)
            
            self.closed.append(tup)
            self._expand(node)

            # Modified debug logging for open set
            count = 0
            for tup, o in self.open.items():
                if count >= 5:
                    break
                logger.debug(f'{o.coord_vec}, {o}')
                count += 1
        
        logger.info(f'Unable to reach {end} from {start}')
        print(f'Unable to reach {end} from {start}')

        return []
    
    def _reconstruct(self, last: "Node") -> List["Node"]:
        res = []
        max_steps = 10000  # Arbitrary large number as a safety check
        steps = 0
        while last and steps < max_steps:
            res.append(last)
            last = last.parent
            steps += 1
        
        if steps == max_steps:
            logger.warning("Path reconstruction exceeded maximum steps. Possible infinite loop.")
        
        return res[::-1]