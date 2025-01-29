from shared.position import Coordinate_Vector
from typing import Optional
from battleground.map import Map
from shared.enums import Movement
from shared.constants import (
    DIST_FWD,
    DIST_BWD,
    DIST_FL,
    DIST_FR,
    DIST_BL,
    DIST_BR
)
from robot.move import (fwd,
                        fwd_left,
                        fwd_right,
                        bwd,
                        bwd_left,
                        bwd_right)


class Node:
    def __init__(
            self,
            coord_vec: Coordinate_Vector,
            g: float,
            h: float,
            parent: Optional["Node"] = None,
            v: Optional[int] = 1,
            s: Optional[int] = 0,
            d: Optional[float] = 0):
        self.coord_vec = coord_vec
        self.g = g
        self.h = h
        self.f = g + h

        # TODO: can be changed to a different data structure (can have a class that stores these variables instead)
        self.v = v # prev motion's vert direction
        self.s = s
        self.d = d

        self.parent = parent

    def copy(self) -> "Node":
        pass

    def __eq__(
            self,
            node: "Node"
            ) -> bool:
        return self.coord_vec.x == node.coord_vec.x and \
        self.coord_vec.y == self.coord_vec.y and \
        self.coord_vec.theta == node.coord_vec.theta

    def __lt__(
            self,
            node: "Node") -> bool:
        return self.f < node.f
    


class AStar:

    def __init__(
            self,
            map:"Map"
    ):
        

        self.map = map
        self.end = None
        self.x_bounds = None
        self.y_bounds = None

    