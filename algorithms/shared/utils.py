import numpy as np
from math import sin, cos

def calc_vector(theta: float, 
                length: float) -> np.array:
    return np.array[cos(theta) * length, sin(theta) * length]

