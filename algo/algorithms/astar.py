import heapq
from math import pi
import numpy as np

from typing import List, Optional

from battleground.map import Map

from shared.enums import Move
from shared.position import Coordinate_Vector
from shared.utils import calc_vector, euclidean
from algorithms.helper.node import Node
from algorithms.helper.path_validation import has_collision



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

        self.map = mp
        self.end = None
        self.x_bounds = None
        self.y_bounds = None

    
    # TODO: _set_bounds(self)

    def _goal(
            self,
            coord_vec: "Coordinate_Vector"
    ) -> bool:
        
        # The coord_vector has to be exact
        # TODO: Have a buffer so that the coordinates and angle does not have to be exact.
        if self.end.x == coord_vec.x and \
        self.end.y == coord_vec.y and \
        self.end.theta == coord_vec.theta:
            return True
        
        return False

    def _expand(
        self,
        node: "Node",
    ):
        start = node.coord_vec

        for move in Move:
            v = move.value[0]
            s = move.value[1]
            d = move.value[2]
            mv = move.value[3]
            f = move.value[4]

            next_coord_vec = f(start)
            next_tup = next_coord_vec.snap().to_tuple()

            if next_tup in self.closed or has_collision(start, mv, self.map):
                continue
            
            # TODO: Penalty system
            # can add a penalty here if there is a change in direction to the robot movement (robot changes its movement vertically or horizontally)

            next_node = Node(next_coord_vec.snap(), next_coord_vec, node.g + d, euclidean(next_coord_vec, self.end), node, v, s, d)

            if self.open_h.get(next_tup, -1) > next_node.f:
                for i, br in enumerate(self.open):
                    if br == next_node:
                        br.f = -1
                        heapq._siftdown(self.open, 0, i)
                        heapq.heappop(self.open)
                        break
            
            heapq.heappush(self.open, next_node)
            self.open_h[next_tup] = next_node.f


    def search(
            self,
            start: "Coordinate_Vector",
            end: "Coordinate_Vector"
    ) -> List["Node"]:
        
        # end_node= Node(end, 0, 0)
        self.end = end
        self.open = [Node(start.snap(), start, 0, 0)]
        self.open_h = {}
        self.closed = []
        # self._set_bounds()

        while self.open:
            node = heapq.heappop(self.open)
            
            # TODO: see if this can be changed
            tup = node.snap_coord_vec.to_tuple()

            if self._goal(node.coord_vec):
                return self._reconstruct(node)
            
            self.closed.append(tup)
            self._expand(node)
        
        return []
    
    def _reconstruct(
            self,
            last: "Node"
    ) -> List["Node"]:
        
        res = []

        while last:
            res.append(last)
            last = last.parent
        
        return res[::-1]