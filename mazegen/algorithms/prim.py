"""Prim's algorithm for maze generation.

Randomised Prim's builds the maze by maintaining a frontier of cells
adjacent to the already-carved region and repeatedly picking one at random.
This produces mazes with a more uniform branch distribution than DFS,
without the strong bias toward long corridors.
"""

from mazegen.cell import Cell
from mazegen.constants import moves
from .abstract import BaseAlgorithm
import random
from typing import Generator, Any


class Prim(BaseAlgorithm):
    """Randomised Prim's spanning-tree algorithm.

    Keeps a stack of frontier cells (cells adjacent to the carved region).
    Each iteration randomly selects one, carves a passage to it, and adds
    its unvisited neighbours to the frontier.
    """

    def run(
        self,
        maze: list[list[Cell]],
        start: tuple[int, int] | None = None,
        _random: bool = True,
    ) -> Generator[Any, Any, Any]:
        """Generate the maze using randomised Prim's algorithm.

        Args:
            maze: The 2-D cell grid to carve.
            start: Optional fixed start coordinates; overrides random start.
            _random: If True, shuffle the frontier each step for random output.
                     If False, always pick the last-added frontier cell.

        Yields:
            tuple[int, int, str]: (x, y, direction) for each wall removed.
        """
        x, y = self.get_start(maze)
        if start is not None:
            x, y = start  # use caller-supplied start if provided

        # initialise the frontier with the starting cell
        stack: list[Cell] = [maze[y][x]]

        while stack:
            if _random:
                # shuffle so any frontier cell can be selected next
                random.shuffle(stack)

            cell = stack[-1]
            x, y = cell.x, cell.y
            self._processed.add(cell)

            steps: list[str] = self.possible_move(cell, maze)

            if not steps:
                # this frontier cell has no unvisited neighbours — remove it
                stack.pop()
                continue

            # pick a passage direction — random in generation mode
            step = steps[0]
            if _random:
                step = random.choice(steps)

            nx, ny = moves[step](x, y)

            # mark and enqueue the neighbour as part of the frontier
            self._processed.add(maze[ny][nx])
            stack.append(maze[ny][nx])
            yield x, y, step
