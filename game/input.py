"""Keyboard input: one backend per platform behind a small shared API.

    start()      -- enter single-key mode (no-op on Windows)
    stop()       -- restore the terminal (always call it, even on Ctrl+C)
    read_key()   -- last action name seen this frame, or None

The rest of the game only ever sees action names ("LEFT", "ENTER", "Q"), never
raw bytes, so all platform differences are contained in this file.
"""

import os
import sys
import time

from game.config import KEY_HOLD_TIMEOUT



# Plain characters -> action names. Enter is CR on Windows and LF on POSIX.
KEY_MAP = {
    "\r": "ENTER",
    "\n": "ENTER",
    " ": "SPACE",
}

# Last time each action was seen, used by held() to approximate key state.
_last_seen = {}



# --------------------------------------------------------------- Windows
try:
    import msvcrt

    # Arrow keys arrive as two bytes: a prefix (\x00 or \xe0) and a scan code.
    # The scan codes happen to be the ASCII letters H/P/K/M.
    SPECIAL_WIN = {"H": "UP", "P": "DOWN", "K": "LEFT", "M": "RIGHT"}

    def start():
        pass          # the Windows console is already in single-key mode

    def stop():
        pass          # nothing to restore

    def _read_token():
        """Return one action name, or None if no key is waiting."""
        if not msvcrt.kbhit():
            return None
        raw = msvcrt.getwch()
        if raw in ("\x00", "\xe0"):
            return SPECIAL_WIN.get(msvcrt.getwch())   # blocking read is safe: paired
        return KEY_MAP.get(raw, raw.upper())


# ----------------------------------------------------------------- POSIX
except ImportError:
    import select
    import termios
    import tty

    # Arrow keys arrive as ESC [ A/B/C/D: the last letter identifies the key.
    SPECIAL_POSIX = {"A": "UP", "B": "DOWN", "C": "RIGHT", "D": "LEFT"}
    _saved = None      # terminal settings to restore in stop()

    def start():
        """Switch the terminal to cbreak: no Enter needed, Ctrl+C still works."""
        global _saved
        if not sys.stdin.isatty():
            raise RuntimeError(
                "stdin is not a terminal - run the game in a real terminal")
        fd = sys.stdin.fileno()
        _saved = termios.tcgetattr(fd)
        tty.setcbreak(fd)          # single key, but Ctrl+C still works

    def stop():
        """Restore the original terminal settings."""
        if _saved is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, _saved)

    def _pending(timeout=0.0):
        """True if at least one byte can be read within `timeout` seconds."""
        return bool(select.select([sys.stdin], [], [], timeout)[0])

    def _read_byte():
        """Read exactly one byte as text. os.read avoids stdin buffering."""
        return os.read(sys.stdin.fileno(), 1).decode(errors="ignore")

    def _read_token():
        """Return one action name, or None if no key is waiting."""
        if not _pending():
            return None
        raw = _read_byte()
        if raw == "\x1b":                     # arrow keys start with ESC [ X
            if not _pending(0.02):
                return None                   # a lone ESC: ignore it
            if _read_byte() != "[":
                return None
            if not _pending(0.02):
                return None
            return SPECIAL_POSIX.get(_read_byte())
        return KEY_MAP.get(raw, raw.upper())


# ---------------------------------------------------------------- shared
def read_key():
    """Return the last action name seen this frame, or None.

    Everything that arrived since the previous frame is drained and only the
    final key is kept: otherwise a fast typist would see the game lag behind
    the key queue.
    """
    last = None
    while True:
        token = _read_token()
        if token is None:
            return last
        _last_seen[token] = time.perf_counter()   # remember when we saw it
        last = token

def held(key):
    """True while `key` still counts as held down.

    Terminals give no key-release events, so "held" is approximated by "seen
    within KEY_HOLD_TIMEOUT". Trade-off: a short coast after release, and a
    possible stutter while the OS repeat delay runs out.
    """
    stamp = _last_seen.get(key)
    if stamp is None:
        return False
    return (time.perf_counter() - stamp) < KEY_HOLD_TIMEOUT

if __name__ == "__main__":
    # Self-test: run "python -m game.input" and press keys.
    import time

    start()
    print("Press keys. Ctrl+C to quit.")
    try:
        while True:
            key = read_key()
            if key:
                print(f"key: {key!r}")
            time.sleep(0.03)
    except KeyboardInterrupt:
        pass
    finally:
        stop()
    print("bye")
