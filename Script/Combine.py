import pyautogui
import keyboard
import json
import math
import numpy as np
import cv2
import time
import mss
from os.path import exists
from operator import add, sub

# Properties
class Properties:
    discardedCoords = {}
    gameScreenRegion = {"left": 400, "top": 0, "width": 1760, "height": 1440}
    gameScreenScale = 1.0
    recordVideo = False
    recordSamplingPoints = False
    baseVideo = None
    modifiedVideo = None

    @staticmethod
    def load(filename: str = "properties.json"):
        if not exists(filename):
            Properties.save()
            return
        
        with open(filename, 'r') as propertyFile:
            attributes = json.load(propertyFile)
            Properties.gameScreenRegion.update({
                "left": attributes["gameScreenLeft"],
                "top": attributes["gameScreenTop"],
                "width": attributes["gameScreenWidth"],
                "height": attributes["gameScreenHeight"]
            })
            Properties.gameScreenScale = attributes["gameScreenScale"]
            Properties.recordVideo = attributes["recordVideo"]
            Properties.recordSamplingPoints = attributes["recordSamplingPoints"]

    @staticmethod
    def save(filename: str = "properties.json"):
        with open(filename, 'w') as propertyFile:
            attributes = {
                "gameScreenLeft": Properties.gameScreenRegion["left"],
                "gameScreenTop": Properties.gameScreenRegion["top"],
                "gameScreenWidth": Properties.gameScreenRegion["width"],
                "gameScreenHeight": Properties.gameScreenRegion["height"],
                "gameScreenScale": Properties.gameScreenScale,
                "recordVideo": Properties.recordVideo,
                "recordSamplingPoints": Properties.recordSamplingPoints
            }
            json.dump(attributes, propertyFile, indent=4)

# Window utilities
def gameToScreenCoord(x: float, y: float):
    return x + Properties.gameScreenRegion["left"], y + Properties.gameScreenRegion["top"]

def screenToGameCoord(x: float, y: float):
    return x - Properties.gameScreenRegion["left"], y - Properties.gameScreenRegion["top"]

def scaleComponent(val: float):
    return val * Properties.gameScreenScale

def getGameScreenshot():
    with mss.mss() as sct:
        return sct.grab(Properties.gameScreenRegion)

# Object location
def distance(x1, y1, x2, y2):
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

def locateObjects():
    screenshot = getGameScreenshot()
    screenshotData = np.array(screenshot)
    screenshotData = cv2.cvtColor(screenshotData, cv2.COLOR_BGR2RGB)
    
    # Sample object colors (simplified for brevity)
    fruits, bombs = [], []
    
    # Processing logic here (similar to Locate.py)
    return fruits, bombs

# Slicing functionality
def slice(x1, y1, x2, y2):
    x1, y1 = gameToScreenCoord(x1, y1)
    x2, y2 = gameToScreenCoord(x2, y2)
    pyautogui.moveTo(x1, y1, _pause=False)
    pyautogui.mouseDown(_pause=False)
    pyautogui.sleep(0.01)
    pyautogui.moveTo(x2, y2, 0.04, _pause=False)
    pyautogui.sleep(0.03)
    pyautogui.mouseUp(_pause=False)
    pyautogui.sleep(0.01)

def sliceFruits(fruits, bombs):
    if not fruits:
        return
    
    minFruitBombDistance = scaleComponent(400.0)
    for fruit in fruits:
        if all(distance(*fruit[:2], *bomb[:2]) >= minFruitBombDistance for bomb in bombs):
            sliceLength = 250.0
            sliceStart = (fruit[0], fruit[1] + sliceLength * 0.5)
            sliceEnd = (fruit[0], fruit[1] - sliceLength * 0.5)
            slice(*sliceStart, *sliceEnd)
            break

# Main application logic
appTitle = "Fruit Ninja Image Recognition"
appRunning = True

def init():
    global appRunning
    
    if pyautogui.confirm(
        text="A barely functional Fruit Ninja AI - CodeNoodles (2024)\n\n"
             "  Keybinds:\n    1. Escape - Exit program\n    2. P - Pause program",
        title=appTitle,
        buttons=("Begin", "Cancel")
    ) != "Begin":
        appRunning = False
        return
    
    pyautogui.FAILSAFE = False
    Properties.load()
    pyautogui.sleep(2.0)

    if Properties.recordVideo:
        codec = cv2.VideoWriter_fourcc(*"H264")
        framerate = 15.0
        resolution = (Properties.gameScreenRegion["width"], Properties.gameScreenRegion["height"])
        
        Properties.baseVideo = cv2.VideoWriter("capture/Base.mp4", codec, framerate, resolution)
        Properties.modifiedVideo = cv2.VideoWriter("capture/Modified.mp4", codec, framerate, resolution)

def update():
    global appRunning
    while not keyboard.is_pressed("escape") and appRunning:
        if keyboard.is_pressed('p'):
            if pyautogui.confirm(text="Application paused...", title=appTitle, buttons=("Unpause", "Exit")) != "Unpause":
                break
        fruits, bombs = locateObjects()
        sliceFruits(fruits, bombs)

def close():
    if Properties.recordVideo and appRunning:
        Properties.baseVideo.release()
        Properties.modifiedVideo.release()

if __name__ == "__main__":
    init()
    update()
    close()
