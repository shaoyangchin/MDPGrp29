from enum import Enum

ALGO_POST_PATH = "http://127.0.0.1:8000/algo/live"

# TODO : Check if these are right with the STM team
BAUD_RATE = 115200
# SERIAL_PORT = "/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0002-if00-port0"
SERIAL_PORT = "/dev/ttyUSB0"

SAVE_DIR = "./savedimages"
OUTPUT_DIR = "./savedyoloimages"  # Directory to save YOLO output images
TASK1_MODEL = "bestv8.pt"
# TASK2_MODEL = "bestVBest.pt"
TASK2_MODEL = "bestVBEST2.pt"

TASK1_STITCHED_PATH = "./stitched_images"

SYMBOL_MAP = {
    "NA": "NA",
    "10": "Bullseye",
    "11": "one",
    "12": "two",
    "13": "three",
    "14": "four",
    "15": "five",
    "16": "six",
    "17": "seven",
    "18": "eight",
    "19": "nine",
    "20": "A",
    "21": "B",
    "22": "C",
    "23": "D",
    "24": "E",
    "25": "F",
    "26": "G",
    "27": "H",
    "28": "S",
    "29": "T",
    "30": "U",
    "31": "V",
    "32": "W",
    "33": "X",
    "34": "Y",
    "35": "Z",
    "36": "up",
    "37": "down",
    "38": "right",
    "39": "left",
    "40": "circle"
}

INVERTED_SYMBOL_MAP = {value: key for key, value in SYMBOL_MAP.items()}
RETRY_LIMIT = 1

class Direction(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


CONFIDENCE_THRESHOLD = 0.01
