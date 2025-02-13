from shared.position import Coordinate_Vector
from typing import Optional
from battleground.map import Map
from shared.enums import Movement


class Node:
    def __init__(
            self,
            snap_coord_vec: Coordinate_Vector,
            coord_vec: Coordinate_Vector,
            g: float,
            h: float,
            parent: Optional["Node"] = None,
            v: Optional[int] = 1,
            s: Optional[int] = 0,
            d: Optional[float] = 0):
        self.snap_coord_vec = snap_coord_vec
        self.coord_vec = coord_vec
        self.g = g
        self.h = h
        self.f = g + h

        # TODO: can be changed to a different data structure (can have a class that stores these variables instead)
        self.v = v # prev motion's vert direction, -1: bwd, 1: fwd
        self.s = s # prev motion's steering direction, -1: left, 0: straight, 1: fwd
        self.d = d # dist

        self.parent = parent

    def copy(self) -> "Node":
        return Node(self.snap_coord_vec, self.coord_vec, self.g, self.h, self.parent, self.v, self.s, self.d)

    def __eq__(
            self,
            node: "Node"
            ) -> bool:
        return self.snap_coord_vec.x == node.coord_vec.x and \
        self.snap_coord_vec.y == node.coord_vec.y and \
        self.snap_coord_vec.theta == node.coord_vec.theta

    def __lt__(
            self,
            node: "Node") -> bool:
        return self.f < node.f
    
    def __str__(self) -> str:
        return f'Node(x:{self.coord_vec.x:6.2f}, y:{self.coord_vec.y:6.2f}, θ:{self.coord_vec.theta:6.2f}, g:{self.g:6.2f}, h:{self.h:6.2f}, f:{self.f:6.2f}), v:{self.v}, s:{self.s}'