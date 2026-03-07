"""Maze hex file exporter.

Provides save_to_hex(), which serialises the maze grid and solution path to a
plain-text file using a single hex digit per cell to encode wall state.
"""

from mazegen.cell import Cell
from mazegen.error import ExportError
from mazegen.constants import MSGTYPES


def save_to_hex(
    entry: tuple[int, int],
    exit: tuple[int, int],
    maze: list[list[Cell]],
    path: list[tuple[int, int, str]],
    filename: str,
) -> str | None:
    """Export the maze to a file using hexadecimal wall encoding.

    File format:
        - One line per maze row: each cell encoded as one uppercase hex digit.
        - A blank line separating the grid from the footer.
        - Entry coordinates as 'x,y'.
        - Exit coordinates as 'x,y'.
        - Solution path as a string of direction letters (e.g. 'NEESSWN').

    Wall encoding per cell (bits of a nibble):
        Bit 0 (value 1): North wall closed
        Bit 1 (value 2): East wall closed
        Bit 2 (value 4): South wall closed
        Bit 3 (value 8): West wall closed

    Args:
        entry: (x, y) coordinates of the maze entry.
        exit: (x, y) coordinates of the maze exit.
        maze: 2-D grid of Cell objects with current wall states.
        path: Ordered list of (x, y, direction) tuples forming the solution.
        filename: Output file path.

    Returns:
        A formatted success message string on success.

    Raises:
        ExportError: On any file I/O failure.
    """
    try:
        with open(filename, "w") as f:
            # write the hex-encoded grid, one row per line
            for row in maze:
                hex_row = "".join(cell.convert_to_hex() for cell in row)
                f.write(hex_row + "\n")

            # write footer: blank line, then entry, exit, and path
            if entry:
                f.write(f"\n{entry[0]},{entry[1]}")
            if exit:
                f.write(f"\n{exit[0]},{exit[1]}")
            if path:
                # join direction strings from each step into a single line
                f.write(f"\n{''.join(step for _, _, step in path)}\n")

        return f"{MSGTYPES[2]} Successfully saved to {filename}"

    except FileNotFoundError:
        raise ExportError(1, f"The file '{filename}' was not found.")
    except PermissionError:
        raise ExportError(1, f"Permission denied for file '{filename}'.")
    except IOError as e:
        raise ExportError(1, f"OS error occurred: {e}")
    except Exception as e:
        raise ExportError(1, f"An unexpected error occurred: {e}")
