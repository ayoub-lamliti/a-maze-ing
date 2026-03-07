"""Depth-First Search maze generation algorithm.

DFS carves passages by always extending the current path as deep as possible
before backtracking. This produces mazes with long, winding corridors and a
high density of dead ends — making them challenging to solve by hand.
"""

from mazegen.cell import Cell
from mazegen.constants import moves
from .abstract import BaseAlgorithm
import random
from typing import Generator, Any


class DFS(BaseAlgorithm):
    """Randomised depth-first search (recursive backtracker).

    Uses an explicit stack to avoid Python recursion limits. At each step it
    picks a random unvisited neighbour, carves through to it, and pushes it
    onto the stack. When no unvisited neighbours remain it backtracks until
    it finds a cell that has one, or the stack is empty.
    """

    def run(
        self,
        maze: list[list[Cell]],
        start: tuple[int, int] | None = None,
        _random: bool = True,
    ) -> Generator[Any, Any, Any]:
        """Generate the maze using depth-first search.

        Args:
            maze: The 2-D cell grid to carve.
            start: Optional fixed start coordinates; overrides random start.
            _random: If True, pick a random neighbour at each step.
                     If False, always pick the first available (deterministic).

        Yields:
            tuple[int, int, str]: (x, y, direction) for each wall removed.
        """
        x, y = self.get_start(maze)
        if start is not None:
            x, y = start  # use caller-supplied start if provided

        stack: list[Cell] = [maze[y][x]]
        total: int = 0  # counts carved cells to know when to stop

        while total < self.total - 1 and stack:
            cell = stack[-1]  # examine the top of the stack (current cell)
            self._processed.add(cell)

            steps: list[str] = self.possible_move(cell, maze)

            if not steps:
                # dead end — backtrack by popping the stack
                stack.pop()
                continue

            # choose next direction — random in generation, first in solving
            step: str = steps[0]
            if _random:
                step = random.choice(steps)

            x, y = cell.x, cell.y
            nx, ny = moves[step](x, y)

            # push the neighbour and continue carving deeper
            stack.append(maze[ny][nx])
            yield x, y, step
            total += 1
