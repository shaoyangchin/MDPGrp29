import heapq
from math import pi
import numpy as np

from typing import List, Optional

from battleground.map import Map
from shared.constants import (
    DIST_FWD,
    DIST_BWD,
    DIST_FL,
    DIST_FR,
    DIST_BL,
    DIST_BR
)
from shared.enums import Movement
from shared.position import Coordinate_Vector
from shared.utils import calc_vector
from algorithms.helper.node import Node

from robot.move import (
    fwd,
    bwd,
    fwd_left,
    fwd_right,
    bwd_left,
    bwd_right
)

class AStar:
    def __init__(
            self,
            mp: "Map"
    ):
        # TODO: perhaps can change the data structure here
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

    
    # TODO: _set_bounds(self)

    def _goal(
            self,
            coord_vec: "Coordinate_Vector"
    ) -> bool:
        
        pass

    def _expand(
        self,
        node: "Node",
    ):
        start = node.coord_vec

        for v, s, d, mv, f in self.moves:
            next_coord_vec = f(start)
            next_tup = next_coord_vec.to_tuple()

            # if next_tup in self.closed


    
    def search(
            self, 
            start: "Coordinate_Vector",
            end: "Coordinate_Vector",
            ) -> List["Coordinate_Vector"]:
        pass

    def _set_bounds(self):
        pass
    
    def search(
            self,
            start: "Coordinate_Vector",
            end: "Coordinate_Vector"
    ) -> List["Node"]:
        
        end_node= Node(end, 0, 0)
        self.end = end
        self.open = [Node(start, 0, 0)]
        self.open_h = {}
        self.closed = []
        # self._set_bounds()

        while self.open:
            node = heapq.heappop(self.open)
            
            # TODO: see if this can be changed
            tup = node.coord_vec.to_tuple()

            if self._goal(node.coord_vec):
                return self._reconstruct()
            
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