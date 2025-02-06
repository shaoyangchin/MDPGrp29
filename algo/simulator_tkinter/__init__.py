import tkinter as tk
import logging
from math import pi
from typing import List
import logging

from battleground.map import Map
from battleground.obstacle import Obstacle
from shared.constants import (
    SCALED_MAP_HEIGHT,
    SCALED_MAP_WIDTH,
    SCALED_OBSTACLE_WIDTH,
    SCALED_ROBOT_MIN_CAMERA_DIST,
    SCALED_ROBOT_WIDTH,
    TK_SCALE,
    WPS_BL,
    WPS_BR,
    WPS_FL,
    WPS_FR
)

from simulator_tkinter.components.canvas import draw_canvas
from simulator_tkinter.components.obstacle import draw_obstacle
from simulator_tkinter.components.robot import draw_robot
from shared.enums import Direction
from shared.position import Coordinate_Vector
from shared.utils import calc_vector
from algorithms.helper.node import Node
import numpy as np

logger = logging.getLogger('MAP')

class Simulator:
    """The Map class displays the obstacles and robot's location at every timestep on a canvas. 
    Traverse the waypoints in discrete timesteps by pressing <Enter> key.
    Attributes:
        window (tkinter.Tk) : Window object
        canvas (tkinter.Canvas) : Canvas object
        path (List[Tuple[float, float, float]]) : List of waypoints that the robot will traverse
        obstacles (List[Tuple[float, float, Direction]]) : List of obstacles
        prev_state (List[int]) : List of canvas object IDs of the robot component, to be deleted at the end of each timestep
    """
    def __init__(self, mp: Map):
        self.window = tk.Tk()
        self.window.geometry(f'{SCALED_MAP_WIDTH}x{SCALED_MAP_HEIGHT}')
        self.window.title('Map')
        # self.window.bind('<Return>', lambda e: self._display_timestep(1))
        # self.window.bind('<Right>', lambda e:self._display_timestep(1))
        # self.window.bind('<Left>', lambda e:self._display_timestep(-1))
        self.canvas = draw_canvas(self.window)
    
    def run(self):
        """Start the GUI"""
        self.window.mainloop()