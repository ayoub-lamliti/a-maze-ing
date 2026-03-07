"""Terminal maze renderer.

MazeRenderer maintains an internal character grid and provides streaming
methods to animate maze generation and path-finding step by step. It also
handles wall colour/shape changes and the progress bar display.
"""

import time
import sys
import os
from collections import namedtuple
from .ui_helpers import print_generation_status
from typing import Any
from .parser import parse_config

# Symbol pairs a display character with its ANSI colour string
Symbol = namedtuple('Symbol', ['char', 'color'])


class MazeRenderer:
    """Renders the maze to the terminal using ANSI escape sequences.

    The renderer maintains a 2-D character grid that mirrors the logical maze.
    Each logical cell maps to a 2×2 block of grid positions plus shared wall
    positions between neighbours. Walls are written as coloured characters;
    open passages as the configured cell symbol.

    Attributes:
        progress: Current event count, used to drive the progress bar.
        total: Expected total events, used to know when generation is complete.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        cell: str,
        cell_color: str,
        wall: str,
        wall_color: str,
        path: str,
        path_color: str,
        pattern: str,
        pattern_color: str,
        start: str,
        end: str,
        bg: str,
    ) -> None:
        """Initialise the renderer and validate all display symbols.

        Args:
            width: Maze width in cells.
            height: Maze height in cells.
            entry: (x, y) of the entry cell.
            exit: (x, y) of the exit cell.
            cell: Character used for open/carved cells.
            cell_color: ANSI colour string for open cells.
            wall: Character used for walls.
            wall_color: ANSI colour string for walls.
            path: Character used for solution path cells.
            path_color: ANSI colour string for path cells.
            pattern: Character used for '42' pattern cells.
            pattern_color: ANSI colour string for pattern cells.
            start: Character used for the entry marker.
            end: Character used for the exit marker.
            bg: ANSI background colour string for entry/exit markers.

        Raises:
            ValueError: If width/height are invalid or any two symbols
                produce the same rendered output.
        """
        if width <= 0 or height <= 0:
            raise ValueError("Width and height couldn't be zero or negative.")

        self.__width = width
        self.__height = height
        self.__entry = entry
        self.__exit = exit

        # store each display element as a (char, color) named tuple
        self.__wall = Symbol(wall, wall_color)
        self.__path = Symbol(path, path_color)
        self.__cell = Symbol(cell, cell_color)
        self.__pattern = Symbol(pattern, pattern_color)
        self.__start = Symbol(start, bg)
        self.__end = Symbol(end, bg)

        self.progress = 0
        # initial estimate; updated by stream methods
        self.total = width * height

        self._validate_symbols()
        self.reset()  # build the blank (all-walls) character grid

    @staticmethod
    def get_color(item: Symbol) -> str:
        """Wrap a Symbol's character in its ANSI colour codes.

        Args:
            item: A Symbol namedtuple with .char and .color fields.

        Returns:
            The coloured string with a reset sequence appended.
        """
        return str(item.color + item.char + "\033[0m")

    @staticmethod
    def clear_screen() -> None:
        """Clear the terminal screen using the OS clear command."""
        os.system("clear")

    def _validate_symbols(self) -> None:
        """Ensure wall, path, cell, and pattern symbols are visually distinct.

        Raises:
            ValueError: If any two symbols produce the same rendered string.
        """
        values = (
            self.get_color(self.__wall),
            self.get_color(self.__path),
            self.get_color(self.__cell),
            self.get_color(self.__pattern),
        )
        if len(set(values)) < len(values):
            raise ValueError("wall, path, cell, and pattern must be different")

    def reset(self) -> None:
        """Rebuild the character grid with all walls closed.

        The internal grid is (width*2 + 1) × (height*2 + 1) characters.
        Each logical cell occupies one grid position; wall positions sit
        between cells and along the border.
        """
        self.__grid = [
            [self.get_color(self.__wall)
             for _ in range((self.__width * 2) + 1)]
            for _ in range((self.__height * 2) + 1)
        ]

    def change_wall(self, item: str, is_color: bool = True) -> None:
        """Update the wall colour or character and redraw the entire maze.

        Replaces every grid position that currently holds the old wall string
        with the new one, then redraws the screen.

        Args:
            item: New colour string (if is_color=True) or new character.
            is_color: If True, update the wall colour. If False, update
                the wall character (shape).
        """
        old = self.get_color(self.__wall)

        # update only the colour or only the character based on the flag
        self.__wall = Symbol(
            item if not is_color else self.__wall.char,
            item if is_color else self.__wall.color,
        )
        self._validate_symbols()
        self.clear_screen()

        # replace every grid cell that still shows the old wall string
        for y, row in enumerate(self.__grid):
            for x, cell in enumerate(row):
                if cell == old:
                    self.__grid[y][x] = self.get_color(self.__wall)
            self.display()

    def stream_path(
        self, path: list[tuple[int, int, str]], show: bool = True
    ) -> None:
        """Animate the solution path onto the maze.

        Resets the progress counter and iterates through each step of the
        path, rendering it with the path or cell colour depending on show.

        Args:
            path: Ordered list of (x, y, direction) steps.
            show: If True, render the path in path colour. If False, erase
                the path by rendering cells in the open-cell colour.
        """
        self.clear_screen()
        self.progress = 0
        self.total = len(path)  # progress bar tracks path steps

        for x, y, step in path:
            # choose colour based on whether we are showing or hiding the path
            self.render(
                x,
                y,
                step,
                self.get_color(self.__path) if
                show else self.get_color(self.__cell),
            )
            # redraw the entry marker if the path passes through it
            if self.__entry == (x, y):
                self.render(
                    x, y, "",
                    self.get_color(self.__start) if show else self.__start[0],
                )
            self.progress += 1

        # always redraw the exit marker at the end
        self.render(
            *self.__exit, "",
            self.get_color(self.__end) if show else self.__end[0],
        )

    def stream_maze(self, gen: Any) -> None:
        """Animate maze generation by consuming a generate() event stream.

        Each event is either a wall-removal step (N/E/S/W), a pattern cell
        marker, or a custom display string. The progress bar is shown until
        all expected events have been processed.

        Args:
            gen: The generator returned by MazeGenerator.generate().
        """
        self.clear_screen()
        self.progress = 1
        self.total = self.__width * self.__height  # base estimate

        for x, y, step in gen:
            # choose the display character based on event type
            match step:
                case "N" | "E" | "S" | "W":
                    item = self.get_color(self.__cell)   # carved passage
                case "pattern":
                    item = self.get_color(self.__pattern)  # '42' pattern cell
                case _:
                    item = step  # custom display value (e.g. emoji)

            self.render(x, y, step, item)
            self.progress += 1

        # place entry and exit markers after the maze is fully rendered
        self.render(*self.__entry, "", self.__start.char)
        self.render(*self.__exit, "", self.__end.char)

    def render(self, x: int, y: int, step: str, value: str) -> None:
        """Update one cell and its wall position in the character grid.

        Maps logical (x, y) to the grid position (gx, gy) = (x*2+1, y*2+1).
        The wall between two adjacent cells is at the midpoint position,
        which is also updated based on the direction of the step.

        Args:
            x: Logical cell column.
            y: Logical cell row.
            step: Direction of the wall removal ('N', 'E', 'S', 'W') or ''
                for placing a marker without touching a wall.
            value: The character string to write at the relevant positions.
        """
        # offsets for the wall position and the neighbour cell position
        offsets = {
            "N": [(0, -1), (0, -2)],
            "E": [(1,  0), (2,  0)],
            "S": [(0,  1), (0,  2)],
            "W": [(-1,  0), (-2,  0)],
        }

        # map logical cell coordinates to the internal grid coordinates
        gx, gy = (x * 2) + 1, (y * 2) + 1
        self.__grid[gy][gx] = value  # update the cell itself

        # update the wall position and the neighbour cell if direction is set
        for dx, dy in offsets.get(step, []):
            self.__grid[gy + dy][gx + dx] = value

        self.display()

    def display(self, sleep: float = 0.01) -> None:
        """
        Redraw the entire character grid and optionally show the progress bar.

        Moves the cursor to the top-left before printing so successive frames
        overwrite each other without scrolling.

        Args:
            sleep: Delay in seconds after drawing (controls animation speed).
        """
        is_perfect = parse_config(sys.argv[1])["PERFECT"]
        # move cursor to top-left of terminal without clearing
        # (in-place redraw)
        sys.stdout.write("\033[H")
        print("\n".join("".join(row) for row in self.__grid), flush=True)

        # show progress bar while generation is still in progress
        if ((is_perfect and not self.progress == self.total)
                or (not is_perfect and self.progress < self.total)):
            print_generation_status(
                self.progress, self.total, self.__width
            )

        time.sleep(sleep)
