"""Maze cell model.

A Cell represents a single tile in the maze grid. It tracks which of its
four walls are closed (1) or open (0) and carries metadata used during
generation and rendering.
"""


class Cell:
    """A single tile in the maze grid.

    Attributes:
        x: Column index (horizontal position).
        y: Row index (vertical position).
        walls: Wall state for each direction — 1 means closed, 0 means open.
        is_42: True when this cell is part of the embedded '42' pattern.
        is_special: True when this cell is the entry or exit point.
        value: Custom display string used for pattern cells.
    """

    def __init__(self, y: int, x: int) -> None:
        """Initialise a cell with all four walls closed.

        Note: Parameters are (y, x) to match how the grid is constructed
        row-by-row, but they are stored as (x, y) for clarity elsewhere.

        Args:
            y: Row index.
            x: Column index.
        """
        # store as (x, y) even though constructor receives (y, x)
        self.x, self.y = x, y

        # all walls start closed; algorithms open them during generation
        self.walls: dict[str, int] = dict(N=1, W=1, S=1, E=1)

        self.is_42: bool = False       # reserved for the '42' pattern cells
        self.is_special: bool = False  # entry or exit cell
        self.value: str = ""           # display override for pattern cells

    def __str__(self) -> str:
        """Return a human-readable coordinate string."""
        return f"(x={self.x} y={self.y})"

    def __repr__(self) -> str:
        """Return the same string as __str__ for debugging convenience."""
        return self.__str__()

    def convert_to_hex(self) -> str:
        """Encode the wall state as a single uppercase hex digit.

        The four walls map to individual bits of a nibble:
            Bit 0 (1): North wall closed
            Bit 1 (2): East wall closed
            Bit 2 (4): South wall closed
            Bit 3 (8): West wall closed

        A closed wall contributes its bit weight; an open wall contributes 0.

        Returns:
            One uppercase hex character from '0' (all open) to 'F'
            (all closed).

        Example:
            >>> c = Cell(0, 0)
            >>> c.remove_wall('E')
            >>> c.remove_wall('S')
            >>> c.convert_to_hex()
            '9'  # binary 1001 → North(1) + West(8)
        """
        weights = {'N': 1, 'E': 2, 'S': 4, 'W': 8}
        return f"{sum(self.walls[d] * w for d, w in weights.items()):X}"

    def remove_wall(self, direction: str) -> None:
        """Open (remove) the wall in the given direction.

        Args:
            direction: One of 'N', 'E', 'S', 'W'.
        """
        self.walls.update({direction: 0})

    def possible_move(self, criteria: int = 1) -> list[str]:
        """Return all directions whose wall value matches the given criteria.

        Args:
            criteria: Wall state to match. Default 1 returns directions where
                the wall is still closed (i.e. passable after removal).

        Returns:
            List of matching direction strings.
        """
        return [key for key, value in self.walls.items() if value == criteria]
