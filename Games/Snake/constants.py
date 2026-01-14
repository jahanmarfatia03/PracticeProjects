import pygame

# Screen settings
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
BLOCK_SIZE = 20

# Colors
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_RED = (255, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (0, 0, 255)

# Game settings
GAME_SPEED = 15

# Directions
UP = (0, -BLOCK_SIZE)
DOWN = (0, BLOCK_SIZE)
LEFT = (-BLOCK_SIZE, 0)
RIGHT = (BLOCK_SIZE, 0)

# Difficulties (Label: FPS)
DIFFICULTIES = [
    ("BABY", 5),
    ("EASY", 10),
    ("NORMAL", 15),
    ("HARD", 25),
    ("EXTREME", 40)
]
