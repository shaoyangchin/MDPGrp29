from math import pi
import numpy as np
from typing import Tuple

from common.consts import (
    SNAP_COORD,
    SNAP_THETA
)

class Position:
    """
    A class to represent a position in 2D space with an orientation.

    Attributes:
    ----------
    x : float
        The x-coordinate of the position.
    y : float
        The y-coordinate of the position.
    theta : float
        The orientation angle (in radians) of the position.

    Methods:
    -------
    snap() -> "Position":
        Snaps the position to the nearest grid defined by SNAP_COORD and SNAP_THETA.
    
    clone() -> "Position":
        Returns a clone of the current position.
    
    add(vec: np.array):
        Adds a vector to the current position.
    
    to_np() -> np.array:
        Converts the position to a numpy array.
    
    to_tuple() -> Tuple[float, float, float]:
        Converts the position to a tuple.
    
    __str__() -> str:
        Returns a string representation of the position.
    """

    def __init__(
        self,
        x: float,
        y: float,
        theta: float
    ):
        """
        Constructs all the necessary attributes for the Position object.

        Parameters:
        ----------
        x : float
            The x-coordinate of the position.
        y : float
            The y-coordinate of the position.
        theta : float
            The orientation angle (in radians) of the position.
        """
        self.x = x
        self.y = y
        self.theta = theta


    def snap(
        self,
    ) -> "Position":
        """
        Snaps the position to the nearest grid defined by SNAP_COORD and SNAP_THETA.

        Returns:
        -------
        Position
            A new Position object with snapped coordinates and orientation.
        """
        x = int(round(self.x / SNAP_COORD) * SNAP_COORD)
        y = int(round(self.y / SNAP_COORD) * SNAP_COORD)
        theta = round(self.theta % (2*pi) / pi * 180 / SNAP_THETA) * SNAP_THETA / 180 * pi

        return Position(x, y, theta)
    

    def clone(self) -> "Position":
        """
        Returns a clone of the current position.

        Returns:
        -------
        Position
            A new Position object with the same coordinates and orientation.
        """
        return Position(self.x, self.y, self.theta)
       

    def add(
        self, 
        vec: np.array
    ):
        """
        Adds a vector to the current position.

        Parameters:
        ----------
        vec : np.array
            A numpy array representing the vector to be added.
        """
        self.x += vec[0]
        self.y += vec[1]


    def to_np(self) -> np.array:
        """
        Converts the position to a numpy array.

        Returns:
        -------
        np.array
            A numpy array containing the x and y coordinates.
        """
        return np.array([self.x, self.y])
    

    def to_tuple(self) -> Tuple[float, float, float]:
        """
        Converts the position to a tuple.

        Returns:
        -------
        Tuple[float, float, float]
            A tuple containing the x-coordinate, y-coordinate, and orientation angle.
        """
        return self.x, self.y, self.theta


    def __str__(self) -> str:
        """
        Returns a string representation of the position.

        Returns:
        -------
        str
            A string representing the position in the format (x:xx.xx, y:xx.xx, θ:xx.xx).
        """
        return f'(x:{self.x:6.2f}, y:{self.y:6.2f}, θ:{self.theta:6.2f})'