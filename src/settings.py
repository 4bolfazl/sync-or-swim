import sys
from pathlib import Path

TITLE = "Sync or Swim"
FPS = 60

TILE_SIZE = 48
DEFAULT_GRID_COLS = 17
DEFAULT_GRID_ROWS = 12
UI_BAR_HEIGHT = TILE_SIZE

ANIMATION_SPEED = 0.15
PLAYER_MOVE_SPEED = 6
PROJECTILE_SPEED = 6
PROJECTILE_RANGE = 1
ENEMY_MOVE_INTERVAL = 1.5

STARTING_LIVES = 3

DIR_DOWN = (0, 1)
DIR_UP = (0, -1)
DIR_LEFT = (-1, 0)
DIR_RIGHT = (1, 0)

COLOR_BG = (20, 12, 28)
COLOR_FLOOR = (48, 44, 46)
COLOR_WALL = (73, 77, 126)
COLOR_PLAYER_A = (255, 106, 151)
COLOR_PLAYER_B = (89, 125, 206)
COLOR_ENEMY = (172, 50, 50)
COLOR_TRAP = (143, 86, 59)
COLOR_PROJECTILE = (255, 0, 68)
COLOR_GOAL = (255, 215, 0)
COLOR_TEXT = (222, 222, 222)
COLOR_ACCENT = (255, 106, 151)
COLOR_OVERLAY = (0, 0, 0)


def get_base_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


BASE_PATH = get_base_path()
ASSETS_DIR = BASE_PATH / "assets"
