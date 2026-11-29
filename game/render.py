"""Frame rendering: build a character grid, then write it to the terminal.

The frame is assembled in memory and written with a single write() starting
from the home position. Nothing is cleared, because every row is repainted,
so the screen does not scroll and does not flicker.
"""

from game.config import (HEIGHT, SHIP_MAX_X, SHIP_MIN_X, SHIP_START_X,
                         SHIP_WIDTH, WIDTH) 

# ANSI escape sequences. Windows needs os.system("") once (see main.py).
HIDE_CURSOR = "\x1b[?25l"   # hide the blinking cursor while playing
SHOW_CURSOR = "\x1b[?25h"   # restore it on exit, always
CURSOR_HOME = "\x1b[H"      # move the cursor to row 1, column 1


def new_grid():
    """Return a HEIGHT x WIDTH grid (list of rows) filled with spaces."""
    grid = []
    for _ in range(HEIGHT):
        row = []
        for _ in range(WIDTH):
            row.append(" ")
        grid.append(row)
    return grid


def put_text(grid, x, y, text):
    """Write `text` at (x, y); characters outside the grid are dropped."""
    for i in range(len(text)):
        gx = x + i
        if 0 <= gx < WIDTH and 0 <= y < HEIGHT:
            grid[y][gx] = text[i]


def draw_border(grid):
    """Draw the frame: '-' top and bottom, '|' sides, '+' in the corners."""
    for x in range(WIDTH):
        grid[0][x] = "-"
        grid[HEIGHT - 1][x] = "-"
    for y in range(HEIGHT):
        grid[y][0] = "|"
        grid[y][WIDTH - 1] = "|"
    grid[0][0] = "+"
    grid[0][WIDTH - 1] = "+"
    grid[HEIGHT - 1][0] = "+"
    grid[HEIGHT - 1][WIDTH - 1] = "+"


def grid_to_text(grid):
    """Join the rows into one string with no trailing newline."""
    lines = []
    for row in grid:
        lines.append("".join(row))
    return "\n".join(lines)


SHIP_SPRITE = "^" * SHIP_WIDTH   # keep in sync with SHIP_WIDTH automatically


def draw_ship(grid, x):
    """Draw the ship with its left edge at column `x`.

    `x` is expected to be a legal cell (SHIP_MIN_X <= x <= SHIP_MAX_X).
    """
    if SHIP_MIN_X <= x <= SHIP_MAX_X:
        for i in range(SHIP_WIDTH):
            grid[HEIGHT - 2][x + i] = SHIP_SPRITE[i]

def draw_overlay(grid, text):
    """Draw one line of text centred in the playfield (used for menus)."""
    x = (WIDTH - len(text)) // 2    # integer centre: WIDTH is odd
    y = HEIGHT // 2
    put_text(grid, x, y, text)


if __name__ == "__main__":
    # Self-test: render one static frame, no game logic involved.
    g = new_grid()
    draw_border(g)
    put_text(g, 2, 2, "SPACE INVADERS")
    put_text(g, 2, 4, "state: running")
    draw_ship(g, SHIP_START_X)
    print(grid_to_text(g))
