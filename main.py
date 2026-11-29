"""Entry point: set up the terminal, then hand control to Game."""

import os

from game.game import Game

if __name__ == "__main__":
    # On Windows this flips the console into ANSI mode; on POSIX it does nothing.
    os.system("")
    Game().run()

    