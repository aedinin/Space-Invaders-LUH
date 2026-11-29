"""Game: main loop, state machine, per-frame update and render."""

import sys
import time

from game.config import (ACTION_KEYS, DT_MAX, FRAME_TIME, HEIGHT, HOLD_GUARD,
                         SHIP_MAX_X, SHIP_MIN_X, SHIP_SPEED, SHIP_START_X,
                         SHIP_STEP, STARTING_LIVES, WIDTH)
from game.input import held, read_key, start, stop
from game.render import (CURSOR_HOME, HIDE_CURSOR, SHOW_CURSOR, draw_border,
                         draw_overlay, draw_ship, grid_to_text, new_grid,
                         put_text)
from game.states import State, next_state


class Game:
    """Holds the whole game state and drives one frame at a time."""

    def __init__(self):
        # --- session state: created once, never reset ---------------------
        self.state = State.MENU
        self.frame = 0
        self.last_time = time.perf_counter()   # timestamp of the previous frame
        self.last_key = None                   # for the auto-repeat guard
        self.last_key_time = 0.0

        # --- round state: reset every time a new game starts -------------
        self.reset_round()

    def reset_round(self):
        """Reset everything that belongs to one play-through (not the session)."""
        self.game_time = 0.0
        self.ship_x = SHIP_START_X
        self.lives = STARTING_LIVES

    def run(self):
        """Hide the cursor, play until QUIT, and always restore the terminal."""
        start()
        sys.stdout.write(HIDE_CURSOR)
        try:
            self.loop()
        finally:
            # Runs on a normal quit, on an exception and on Ctrl+C.
            sys.stdout.write(SHOW_CURSOR)
            stop()
        print(f"\nloop ended, game_time {self.game_time:.2f}")

    def loop(self):
        """The game loop: one frame per iteration, until the state is QUIT."""
        while self.state is not State.QUIT:
            self.step()

    def step(self):
        """One frame: time -> input -> state -> update -> render -> throttle."""
        frame_start = time.perf_counter()

        # Real seconds since the previous frame, capped so that a long stall
        # (window drag, sleeping laptop) cannot make the ship teleport.
        dt = frame_start - self.last_time
        self.last_time = frame_start
        if dt > DT_MAX:
            dt = DT_MAX

        key = self.read_input()
        self.handle_key(key)
        self.update(dt, key)
        self.render()

        # Sleep whatever is left of this frame's budget to hold TARGET_FPS.
        sleep_time = FRAME_TIME - (time.perf_counter() - frame_start)
        if sleep_time > 0:
            time.sleep(sleep_time)

        self.frame = self.frame + 1

    def read_input(self):
        """Read one key and drop auto-repeat for action keys.

        Holding a key makes the OS generate one event per repeat, which would
        toggle pause 30 times per second. Movement keys are not in ACTION_KEYS,
        because they are meant to repeat while held.
        """
        key = read_key()
        if key is None:
            return None

        now = time.perf_counter()
        same = (key == self.last_key)
        gap = now - self.last_key_time
        self.last_key = key
        self.last_key_time = now

        if same and gap < HOLD_GUARD and key in ACTION_KEYS:
            return None
        return key

    def handle_key(self, key):
        """Let the state machine decide whether this key changes the state."""
        new_state = next_state(self.state, key)

        # Starting a new game must not inherit the previous round's position,
        # lives or timer.
        if self.state is State.MENU and new_state is State.RUNNING:
            self.reset_round()

        if new_state is not self.state:
            self.state = new_state

    def update(self, dt, key):
        """Advance the world by `dt` seconds; skipped unless the game is running."""
        if self.state is not State.RUNNING:
            return

        # Nobody can lose the last life yet, but keep the transition here so
        # the loop always ends up in GAME_OVER exactly once.
        if self.lives <= 0:
            self.state = State.GAME_OVER
            return

        self.game_time = self.game_time + dt

        # Speed is in columns per second, so frame rate does not affect it.
        # Movement keys are level-triggered: ask whether they are held now,
        # instead of waiting for a key-repeat event.
        if held("LEFT"):
            self.ship_x = self.ship_x - SHIP_SPEED * dt
        if held("RIGHT"):
            self.ship_x = self.ship_x + SHIP_SPEED * dt

        # Keep the float inside the legal cell range; WIDTH-1 is the right wall.
        if self.ship_x < SHIP_MIN_X:
            self.ship_x = SHIP_MIN_X
        if self.ship_x > SHIP_MAX_X:
            self.ship_x = SHIP_MAX_X
    
    def snapped_ship_x(self):
        """Nearest legal ship column, so the ship moves in whole SHIP_STEP jumps.

        ship_x stays a float (smooth physics); only the drawn position snaps.
        """
        steps = int((self.ship_x - SHIP_MIN_X) / SHIP_STEP + 0.5)
        return SHIP_MIN_X + steps * SHIP_STEP

    def render(self):
        """Build the frame in memory, then write it in one go."""
        grid = new_grid()
        draw_border(grid)

        # `int()` because ship_x is a float: physics uses floats, drawing does not.
        draw_ship(grid, self.snapped_ship_x())

        # HUD lines. These will move into a proper HUD once score and lives exist.
        put_text(grid, 2, 2, "SPACE INVADERS")
        put_text(grid, 2, 4, f"state: {self.state.value}")
        put_text(grid, 2, HEIGHT - 3,
                 f"frame: {self.frame}  game_time: {self.game_time:.1f}")

        # Menus are drawn on top of the playfield.
        if self.state is State.MENU:
            draw_overlay(grid, "PRESS ENTER TO START")
        elif self.state is State.PAUSED:
            draw_overlay(grid, "PAUSED - PRESS P TO RESUME")
        elif self.state is State.GAME_OVER:
            draw_overlay(grid, "GAME OVER - PRESS R")

        # One write from the home position: no scroll, no flicker.
        sys.stdout.write(CURSOR_HOME + grid_to_text(grid))
        sys.stdout.flush()
