"""Maze path-finding solver.

The Solver class uses any BaseAlgorithm instance to traverse the carved maze
and reconstruct the shortest path from entry to exit via parent tracking.
"""

from mazegen.cell import Cell
from mazegen.algorithms.abstract import BaseAlgorithm
from mazegen.constants import moves


class Solver:
    """Finds the solution path through a generated maze.

    Works by running a traversal algorithm (typically BFS for shortest path)
    on the already-carved grid — walls are not removed, only open passages
    are followed. The path is reconstructed by tracing parent pointers
    backward from the exit to the entry.

    Attributes:
        entry: (x, y) coordinates of the maze entry point.
        exit: (x, y) coordinates of the maze exit point.
    """

    def __init__(self, entry: tuple[int, int], exit: tuple[int, int]) -> None:
        """Initialise the solver with entry and exit coordinates.

        Args:
            entry: (x, y) of the entry cell.
            exit: (x, y) of the exit cell.
        """
        self.entry = entry
        self.exit = exit

    def find_path(
        self,
        maze: list[list[Cell]],
        algo: BaseAlgorithm,
    ) -> list[tuple[int, int, str]]:
        """Find and return the path from entry to exit.

        Runs the given algorithm in non-random mode
        (wall=0, open passages only)
        and records each cell's parent. Once the exit is reached, the path is
        reconstructed by following parent pointers back to the entry.

        Args:
            maze: The fully generated 2-D cell grid.
            algo: An initialised algorithm instance to use for traversal.
                  Use BFS for shortest-path guarantees.

        Returns:
            Ordered list of (x, y, direction) tuples from entry to exit.
            Returns an empty list if no path exists.
        """
        path: list[tuple[int, int, str]] = []

        # parent map: maps each visited cell to
        # the (x, y, step) that reached it
        parents: dict[tuple[int, int], tuple[int, int, str] | None] = {
            self.entry: None  # entry has no parent
        }

        # traverse the maze following open walls only
        # (_random=False for BFS order)
        for x, y, step in algo.run(maze, self.entry, False):
            if (x, y) == self.exit:
                break  # stop as soon as the exit is reached

            nx, ny = moves[step](x, y)
            parents[(nx, ny)] = (x, y, step)  # record how we got to (nx, ny)

        # reconstruct path by walking parent pointers from exit back to entry
        temp: tuple[int, int] | None = self.exit
        while temp is not None and temp != self.entry:
            entry = parents.get(temp)
            if entry is None:
                break  # exit is unreachable from entry
            path.append(entry)
            temp = (entry[0], entry[1])

        # reverse so the path runs from entry → exit
        return path[::-1]
