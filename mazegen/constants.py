"""Global constants for the mazegen package.

Defines ANSI colour/font codes, directional helpers, the '42' pattern layout,
message prefixes, and the display symbols used by the renderer.
"""

from collections.abc import Callable

# ── Terminal colours (ANSI escape sequences) ─────────────────────────────────
COLORS: dict[str, str] = {
    "WHITE":   "\033[38m",
    "RED":     "\033[31m",
    "YELLOW":  "\033[33m",
    "BLUE":    "\033[34m",
    "CYAN":    "\033[36m",
    "MAGENTA": "\033[92m",
    "GREEN":   "\033[32m",
    "BG":      "\033[42m",  # green background — used for entry/exit markers
    "RESET":   "\033[0m",   # resets all colour and style attributes
}

# ── Terminal font styles (ANSI escape sequences) ─────────────────────────────
FONT: dict[str, str] = {
    "ITALIC": "\033[3m",
    "BOLD":   "\033[1m",
}

# ── Opposite direction lookup ────────────────────────────────────────────────
# Used when removing walls: opening a wall on one cell must also open the
# corresponding wall on the neighbouring cell.
opposite: dict[str, str] = {
    "N": "S",
    "E": "W",
    "W": "E",
    "S": "N",
}

# ── Movement lambdas ─────────────────────────────────────────────────────────
# Given (x, y), each lambda returns the (x, y) of the neighbour in that
# direction.
moves: dict[str, Callable[[int, int], tuple[int, int]]] = {
    "N": lambda x, y: (x, y - 1),  # up
    "S": lambda x, y: (x, y + 1),  # down
    "E": lambda x, y: (x + 1, y),  # right
    "W": lambda x, y: (x - 1, y),  # left
}

# ── '42' pattern definition ──────────────────────────────────────────────────
# Cells listed here are stamped onto the grid as fully closed (isolated) tiles,
# forming the number "42" when rendered. Coordinates are (dx, dy) offsets from
# the top-left of the pattern bounding box. The generator centres the pattern
# automatically. An optional third element overrides the cell's display value.
pattern: dict = {
    "width": 9,   # bounding box spans columns 0–8 (9 cells wide)
    "height": 5,  # bounding box spans rows 0–4 (5 cells tall)
    "coor": {
        "four": [
            (0, 0), (0, 1), (0, 2),       # left vertical stroke
            (1, 2), (2, 2, "1️⃣ "),        # horizontal crossbar with emoji
            (3, 2, "3️⃣ "),                # right vertical / crossbar join
            (3, 0), (3, 1),               # right vertical stroke (top half)
            (3, 3), (3, 4),               # right vertical stroke (bottom half)
        ],
        "two": [
            (5, 0), (6, 0), (7, 0), (8, 0),  # top horizontal bar
            (8, 1), (8, 2),                  # right vertical stroke
            (5, 2, "3️⃣ "), (6, 2, "7️⃣ "), (7, 2),  # middle bar with emojis
            (5, 3),                          # left vertical stroke (bottom)
            (5, 4), (6, 4), (7, 4), (8, 4),  # bottom horizontal bar
        ],
    },
}

# ── Coloured message type prefixes ───────────────────────────────────────────
# Index matches the 'type' parameter used in MazeError subclasses:
#   0 = WARNING, 1 = ERROR, 2 = DONE, 3 = INFO
MSGTYPES: list[str] = [
    f"{COLORS['YELLOW']}=> WARNING:{COLORS['RESET']}",
    f"{COLORS['RED']}=> ERROR:{COLORS['RESET']}",
    f"{COLORS['GREEN']}=> DONE:{COLORS['RESET']}",
    f"{COLORS['BLUE']}=> INFO:{COLORS['RESET']}",
]

# ── Display symbols ──────────────────────────────────────────────────────────
PATTERN = "🔥"   # rendered inside each '42' pattern cell
START = "🏁"   # entry cell marker
END = "🏆"   # exit cell marker
PATH = "██"   # filled block used for the solution path
SOLID = "  "   # two spaces representing an open/carved cell
WALL_BROKEN = "🧱"  # exported for optional external use

# Wall characters cycled by the 'change shape' menu option
WALLS = ["██", "🧱", "⬛", "⬜", "🪟", "🧊"]

# Ordered colour keys used when cycling wall colours in the menu
KEYS_COLOR = list(COLORS.keys())
