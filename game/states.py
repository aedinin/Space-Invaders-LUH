"""State machine: which state we are in, and what a key does to it.

The keys handled here are action names produced by game/input.py, not raw
characters ("ENTER", "P", "Q", "R"). Unknown keys leave the state unchanged,
so next_state() is always safe to call once per frame.
"""

from enum import Enum


class State(Enum):
    """The five modes the game can be in."""

    MENU = "menu"
    RUNNING = "running"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    QUIT = "quit"


def next_state(state, key):
    """Return the state that follows `state` when `key` is pressed.

    Pure function: it modifies nothing and only decides. That makes it easy to
    test without a terminal.
    """
    if state is State.MENU:
        if key == "ENTER":
            return State.RUNNING
        if key == "Q":
            return State.QUIT
    elif state is State.RUNNING:
        if key == "P":
            return State.PAUSED
        if key == "Q":
            return State.QUIT
    elif state is State.PAUSED:
        if key == "P":
            return State.RUNNING
        if key == "Q":
            return State.QUIT
    elif state is State.GAME_OVER:
        if key == "R":
            return State.MENU
        if key == "Q":
            return State.QUIT

    return state  # no transition matched: stay in the current state
