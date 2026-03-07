"""Maze generator.

MazeGenerator builds the maze grid, stamps the '42' pattern, validates
inputs, and drives the chosen algorithm to carve passages. It exposes a
generate() generator that yields wall-removal events consumed by the renderer.
"""

from .algorithms import DFS, Prim, BFS
from .cell import Cell
from .constants import pattern, moves, opposite
from .error import MazeGeneratorError
import random
from typing import Generator, Any


class MazeGenerator:
    """Builds and manages the maze grid.

    Attributes:
        entry: (x, y) coordinates of the maze entry point.
        exit: (x, y) coordinates of the maze exit point.
        perfect: Whether maze is perfect (single path between any two cells).
        maze: 2-D grid of Cell objects.
        total: Number of non-pattern cells — used by algorithms
        as a stop count.
        seed: RNG seed used for reproducibility (None = random each run).
        algorithm: The generation algorithm class (DFS, BFS, or Prim).
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        algorithm: type[BFS] | type[DFS] | type[Prim],
        perfect: bool = True,
        seed: int | None = None,
    ) -> None:
        """Initialise the maze generator.

        Builds the grid, stamps the '42' pattern, marks entry/exit cells,
        and validates all inputs. Pattern errors are stored in the log
        rather than raised, so the program can continue with a plain maze.

        Args:
            width: Number of columns in the maze.
            height: Number of rows in the maze.
            entry: (x, y) coordinates of the entry cell.
            exit: (x, y) coordinates of the exit cell.
            algorithm: Generation algorithm class to use.
            perfect: If True, produce a perfect maze (spanning tree, one path).
            seed: Optional RNG seed for deterministic output.
        """
        self.__width: int = width
        self.__height: int = height
        self.entry: tuple[int, int] = entry
        self.exit: tuple[int, int] = exit
        self.perfect = perfect

        # build the full grid — all walls start closed
        self.maze: list[list[Cell]] = [
            [Cell(col, row) for row in range(self.width)]
            for col in range(self.height)
        ]

        # total tracks carvable cells; decremented for each pattern cell added
        self.total = self.height * self.width

        self.seed: int | None = seed
        if seed is not None:
            random.seed(seed)  # seed the RNG for reproducible mazes

        self.algorithm: type[BFS] | type[DFS] | type[Prim] = algorithm
        self.__generated = False   # prevents re-running the full algorithm
        self.__log: str | None = None

        # stamp the pattern — log a warning if the maze is too small
        try:
            self._add_pattern()
        except MazeGeneratorError as e:
            self.__log = str(e)

        self._add_special_flag()
        self._validate_inputs()

    # ── Properties ───────────────────────────────────────────────────────────

    @property
    def width(self) -> int:
        """Maze width in cells (read-only)."""
        return self.__width

    @property
    def height(self) -> int:
        """Maze height in cells (read-only)."""
        return self.__height

    @property
    def log(self) -> str | None:
        """Warning message from generation, or None if everything was fine."""
        return self.__log

    # ── Private helpers ──────────────────────────────────────────────────────

    def _add_pattern(self) -> None:
        """Stamp the '42' pattern onto the grid as fully-closed cells.

        Each matching cell is marked is_42=True and excluded from the
        carvable total so algorithms skip them.

        Raises:
            MazeGeneratorError: If pattern data is invalid
            or maze is too small.
        """
        width = pattern.get("width", 0)
        height = pattern.get("height", 0)
        coor = pattern.get("coor", None)

        # validate the pattern definition loaded from constants
        if (
            not isinstance(width, int)
            or not isinstance(height, int)
            or not isinstance(coor, dict)
            or width <= 0
            or height <= 0
        ):
            raise MazeGeneratorError(0, "Invalid pattern data.")

        # require at least 1-cell border around the pattern on all sides
        if self.width < width + 2 or self.height < height + 2:
            raise MazeGeneratorError(0, "Maze too small to draw '42' pattern.")

        # centre the pattern in the maze
        offset_y = (self.height - height) // 2
        offset_x = (self.width - width) // 2

        for data in coor.values():
            for dx, dy, *value in data:
                x, y = (offset_x + dx, offset_y + dy)
                if 0 <= y < self.height and 0 <= x < self.width:
                    self.maze[y][x].is_42 = True
                    # use provided display value or fall back to "pattern"
                    self.maze[y][x].value = (
                        "pattern" if len(value) == 0 else value[0]
                    )
                    self.total -= 1  # exclude from carvable count

    def _add_special_flag(self) -> None:
        """Mark the entry and exit cells as special.

        Special cells are always eligible for extra wall breaks in imperfect
        mode, regardless of the random probability threshold.
        """
        x, y = self.entry
        self.maze[y][x].is_special = True
        x, y = self.exit
        self.maze[y][x].is_special = True

    def _validate_inputs(self) -> None:
        """Validate maze dimensions and entry/exit coordinates.

        Raises:
            MazeGeneratorError: On any invalid configuration.
        """
        if self.width <= 0 or self.height <= 0:
            raise MazeGeneratorError(
                1, "width and height couldn't be zero or negative."
            )
        if self.exit == self.entry:
            raise MazeGeneratorError(
                1, "entry and exit points couldn't be the same.")

        sx, sy = self.entry
        ex, ey = self.exit

        # entry/exit must not land on a pattern cell
        if self.maze[sy][sx].is_42 or self.maze[ey][ex].is_42:
            raise MazeGeneratorError(
                1, "exit and entry point must not be inside pattern."
            )
        if self.width < 2 or self.height < 2:
            raise MazeGeneratorError(1, "width and height must be at least 2.")

    # ── Public generators ────────────────────────────────────────────────────

    def generate(self) -> Generator[Any, Any, Any]:
        """Generate the maze and yield wall-removal events for the renderer.

        Runs the chosen spanning-tree algorithm to carve passages, then —
        if PERFECT is False — yields extra wall-break events from
        _add_extra_loops to create multiple paths. Finally yields pattern
        cell events so the renderer can colour them.

        Yields:
            tuple[int, int, str]: (x, y, step) where step is a direction
            ('N', 'E', 'S', 'W') for a wall removal, or a display string
            for a pattern cell.
        """
        # re-generation uses total=0 so the algorithm terminates immediately
        # after visiting existing cells, preserving the current grid layout
        gen = self.algorithm(self.width, self.height, self.total)
        if self.__generated:
            gen = self.algorithm(self.width, self.height, 0)

        # main carving loop — remove walls on both sides of each passage
        for x, y, step in gen.run(self.maze):
            self.maze[y][x].remove_wall(step)
            nx, ny = moves[step](x, y)
            self.maze[ny][nx].remove_wall(opposite[step])
            yield x, y, step

        # imperfect mode: break additional walls to create extra loops
        if not self.perfect:
            yield from self._add_extra_loops()

        # yield pattern cells last so they render on top of the carved maze
        for row in self.maze:
            for cell in row:
                if cell.is_42:
                    yield cell.x, cell.y, cell.value

        self.__generated = True

    def _add_extra_loops(self) -> Generator[Any, Any, Any]:
        """Break extra walls to turn a perfect maze into an imperfect one.

        Iterates every non-pattern cell and, with ~50% probability, removes
        one additional closed internal wall. Special cells (entry/exit) always
        get a wall broken to guarantee connectivity variety.

        Yields:
            tuple[int, int, str]: Same (x, y, step) format as generate().
        """
        for row in self.maze:
            for cell in row:
                # skip pattern cells — they must stay fully closed
                if cell.is_42:
                    continue

                possible = cell.possible_move()

                # require at least 3 closed walls so the cell still has
                # meaningful walls to break after the spanning tree carved it
                if len(possible) < 3:
                    continue

                # build list of breakable internal walls
                # (in-bounds, non-pattern)
                steps = []
                for step in possible:
                    nx, ny = moves[step](cell.x, cell.y)
                    in_bounds = 0 <= nx < self.width and 0 <= ny < self.height
                    if in_bounds and not self.maze[ny][nx].is_42:
                        steps.append(step)

                # normal cells: skip ~50% of the time; special cells:
                # always break
                if not cell.is_special and (
                    len(steps) < 1 or random.randrange(0, 10) < 5
                ):
                    continue

                # pick a random direction and remove the wall on both sides
                step = random.choice(steps)
                yield cell.x, cell.y, step
                cell.remove_wall(step)
                nx, ny = moves[step](cell.x, cell.y)
                self.maze[ny][nx].remove_wall(opposite[step])
