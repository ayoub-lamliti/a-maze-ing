"""Breadth-First Search maze generation and path-finding algorithm.

As a generator, BFS carves passages by exploring cells level by level,
producing mazes with many short branches and a more uniform structure
compared to DFS. As a solver, it always finds the shortest path between
entry and exit.
"""

from mazegen.cell import Cell
from mazegen.constants import moves
from .abstract import BaseAlgorithm
import random
from typing import Generator, Any


class BFS(BaseAlgorithm):
    """Randomised breadth-first search.

    Internally uses a list as a queue. When _random is True, the queue is
    shuffled each iteration to introduce randomness while preserving the
    broad exploration pattern characteristic of BFS.
    """

    def run(
        self,
        maze: list[list[Cell]],
        start: tuple[int, int] | None = None,
        _random: bool = True,
    ) -> Generator[Any, Any, Any]:
        """Generate the maze (or find a path) using breadth-first search.

        Args:
            maze: The 2-D cell grid to traverse.
            start: Optional fixed start coordinates; overrides random start.
            _random: If True, shuffle the queue each step for varied mazes.
                     If False, process cells strictly in insertion order
                     (used by Solver for shortest-path guarantees).

        Yields:
            tuple[int, int, str]: (x, y, direction) for each wall removed
            or passage traversed.
        """
        x, y = self.get_start(maze)
        if start is not None:
            x, y = start  # caller-supplied start overrides the random one

        # the queue starts with the initial cell
        stack: list[Cell] = [maze[y][x]]

        while stack:
            if _random:
                # shuffle to randomise which frontier cell is processed next
                random.shuffle(stack)

            cell = stack[-1]
            x, y = cell.x, cell.y
            self._processed.add(cell)

            steps: list[str] = self.possible_move(cell, maze)
            stack.pop()  # remove the processed cell from the queue

            for step in steps:
                nx, ny = moves[step](x, y)
                # insert new cells at the front to maintain BFS order
                stack.insert(0, maze[ny][nx])
                self._processed.add(maze[ny][nx])
                yield x, y, step
