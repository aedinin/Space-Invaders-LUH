"""Tunable constants for the whole game.

Nothing else hard-codes these numbers, so changing a value here changes the
game everywhere. Units are noted per line.
"""

# --- Frame timing -----------------------------------------------------------
TARGET_FPS = 30                 # frames per second the game aims for
FRAME_TIME = 1.0 / TARGET_FPS   # seconds per frame (~0.033 s)
DT_MAX = 0.1                    # cap on dt (s): a stalled frame must not fling the ship
HOLD_GUARD = 0.15               # (s) auto-repeat guard for action keys, see Game.read_input

# --- Playfield (in characters) ----------------------------------------------
WIDTH = 41                      # odd, so one character can sit exactly in the middle
HEIGHT = 18                     # rows, including the top and bottom border

# --- Player ship ------------------------------------------------------------
SHIP_SPEED = 20.0               # columns per second
STARTING_LIVES = 3              # lives at the start of a round
ACTION_KEYS = ("ENTER", "P", "Q", "R", "SPACE")     # edge-triggered keys (debounced)

SHIP_WIDTH = 3
SHIP_STEP = SHIP_WIDTH
SHIP_MIN_X = 1                          # leftmost start column (just inside the wall)
SHIP_MAX_X = WIDTH - 1 - SHIP_WIDTH     # rightmost start column: 37 when WIDTH=41
SHIP_START_X = SHIP_MIN_X + ((SHIP_MAX_X - SHIP_MIN_X) // SHIP_STEP // 2) * SHIP_STEP

# One tap must move exactly one cell, so the hold window equals one step.
# Derived on purpose: change SHIP_SPEED or SHIP_STEP and this follows.
KEY_HOLD_TIMEOUT = SHIP_STEP / SHIP_SPEED      # 0.15 s