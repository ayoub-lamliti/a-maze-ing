"""Abstract base class for maze generation algorithms.

All concrete algorithms (DFS, BFS, Prim) inherit from BaseAlgorithm and
implement the run() method, which yields wall-removal events consumed by
MazeGenerator.generate().
"""

from abc import ABC, abstractmethod
from random import randrange
import random
from mazegen.cell import Cell
from mazegen.constants import moves
from typing import Generator, Any


class BaseAlgorithm(ABC):
    """Shared scaffolding for all maze generation algorithms.

    Handles grid dimensions, a random start cell, and the set of visited
    cells. Subclasses only need to implement run().

    Attributes:
        wall: Wall state value to match when looking for uncarved passages (1).
        total: Number of carvable cells — used as a stop condition by DFS.
    """

    def __init__(
        self,
        width: int,
        height: int,
        total: int,
        wall: int = 1,
        seed: int | None = None,
    ) -> None:
        """Initialise the algorithm with maze dimensions and a random start.

        Args:
            width: Number of columns in the maze.
            height: Number of rows in the maze.
            total: Total carvable cells (excludes pattern cells).
            wall: Wall state to match for valid moves (default 1 = closed).
            seed: Optional RNG seed for reproducibility.

        Raises:
            ValueError: If width or height is not a positive integer.
        """
        super().__init__()
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive integers.")

        self.__width = width
        self.__height = height

        # pick a random start cell within the interior of the grid
        self._start = (
            randrange(0, self.__width - 1),
            randrange(0, self.__height - 1),
        )

        self._processed: set[Cell] = set()  # tracks visited cells
        self.wall: int = wall
        self.total: int = total

        if seed is not None:
            random.seed(seed)

    def get_start(self, maze: list[list[Cell]]) -> tuple[int, int]:
        """Return the start cell coordinates, falling back to (0, 0) if needed.

        If the randomly chosen start cell belongs to the '42' pattern, the
        algorithm starts at (0, 0) instead.

        Args:
            maze: The full 2-D cell grid.

        Returns:
            (x, y) coordinates of a valid, non-pattern start cell.
        """
        x, y = self._start
        # pattern cells cannot be used as a starting point
        if maze[y][x].is_42:
            x, y = 0, 0
        return x, y

    @abstractmethod
    def run(
        self,
        maze: list[list[Cell]],
        start: tuple[int, int] | None = None,
        random: bool = True,
    ) -> Generator[Any, Any, Any]:
        """Run the algorithm and yield wall-removal events.

        Args:
            maze: The 2-D cell grid to carve.
            start: Optional fixed start cell; overrides the random start.
            random: If True, randomise traversal order for varied output.

        Yields:
            tuple[int, int, str]: (x, y, direction) for each wall removed.
        """
        pass

    def check_cell(
        self,
        maze: list[list[Cell]],
        cell: Cell,
        wall: str,
    ) -> bool:
        """
        Check whether moving through a wall leads to an unvisited valid cell.

        Args:
            maze: The 2-D cell grid.
            cell: The current cell being evaluated.
            wall: Direction to check ('N', 'E', 'S', 'W').

        Returns:
            True if the wall is closed and the neighbour has not been visited.
        """
        nx, ny = moves[wall](cell.x, cell.y)
        return cell.walls.get(wall) == self.wall and self.check_is_processed(
            maze[ny][nx]
        )

    def check_is_processed(self, cell: Cell) -> bool:
        """
        Return True if the cell has not been visited and is not a pattern cell.

        Args:
            cell: The cell to evaluate.

        Returns:
            True when the cell is eligible to be carved into.
        """
        return cell not in self._processed and not cell.is_42

    def possible_move(self, c: Cell, maze: list[list[Cell]]) -> list[str]:
        """
        Return all valid directions from a cell that lead to unvisited cells.

        Directions are only included when the neighbour is within bounds and
        has not yet been visited.

        Args:
            c: The current cell.
            maze: The 2-D cell grid.

        Returns:
            List of valid direction strings ('N', 'E', 'S', 'W').
        """
        moves_check = {
            "N": (c.y > 0 and self.check_cell(maze, c, "N")),
            "W": (c.x > 0 and self.check_cell(maze, c, "W")),
            "S": (c.y < self.__height - 1 and self.check_cell(maze, c, "S")),
            "E": (c.x < self.__width - 1 and self.check_cell(maze, c, "E")),
        }
        return [key for key, value in moves_check.items() if value]
