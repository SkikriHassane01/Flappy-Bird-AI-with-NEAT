"""Managing game settings and constants."""
from pygame import font

# Window settings (sized to display scaled background + ground at FLOOR_Y)
WIN_WIDTH = 500
WIN_HEIGHT = 800
FLOOR_Y = 730

# Gameplay variables
FPS = 30            # frames per second
MAX_ROTATION = 25   # maximum upward bird tilt (degrees)
ROT_VEL = 20        # downward rotation step per frame
ANIMATION_TIME = 5  # wing animation frame cadence

# Pipe settings
GAP = 200           # vertical gap between top and bottom pipes
VEL = 5             # horizontal scroll speed (px/frame)

font.init()
STATE_FONT = font.SysFont("comicsans", 40)
HUD_FONT = font.SysFont("comicsans", 24)
