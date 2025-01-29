from math import pi
import numpy as np
from shared.position import Coordinate_Vector
from shared.enums import Movement
from battleground.map import Map

def has_collision(
        start: "Coordinate_Vector",
        movement: "Movement",
        map: "Map"
) -> bool:
    pass