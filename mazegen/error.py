"""Custom exception hierarchy for the mazegen package.

All exceptions inherit from MazeError, which formats error messages with a
coloured prefix and the name of the component that raised the error.
"""

from .constants import MSGTYPES


class MazeError(Exception):
    """Base exception for all mazegen errors.

    Formats the message as:
        '<COLOURED_TYPE> in [<context>] <message>'

    Attributes:
        type: Coloured prefix string from MSGTYPES.
        context: Name of the component that raised the error.
        message: Human-readable description of what went wrong.
    """

    def __init__(self, type: int, context: str, message: str) -> None:
        """Initialise a MazeError.

        Args:
            type: Index into MSGTYPES — 0=WARNING, 1=ERROR, 2=DONE, 3=INFO.
            context: Component name included in the formatted output.
            message: Description of the error.
        """
        super().__init__(message)
        # fall back gracefully if an out-of-range index is passed
        self.type = MSGTYPES[type] or "UNKNOWN ERROR:"
        self.context = context
        self.message = message

    def __str__(self) -> str:
        """Return the fully formatted error string."""
        return f"{self.type} in [{self.context}] {self.message}"


class MazeGeneratorError(MazeError):
    """Raised by MazeGenerator for invalid input or generation failures."""

    def __init__(self, type: int, message: str) -> None:
        """Initialise with the MazeGenerator context.

        Args:
            type: Severity index (see MazeError).
            message: Error description.
        """
        super().__init__(type, "MazeGenerator", message)


class MazeSolverError(MazeError):
    """Raised by Solver when path-finding fails or input is invalid."""

    def __init__(self, type: int, message: str) -> None:
        """Initialise with the MazeSolver context.

        Args:
            type: Severity index (see MazeError).
            message: Error description.
        """
        super().__init__(type, "MazeSolver", message)


class MazeRenderError(MazeError):
    """Raised by MazeRenderer for invalid dimensions or symbol conflicts."""

    def __init__(self, type: int, message: str) -> None:
        """Initialise with the MazeRenderer context.

        Args:
            type: Severity index (see MazeError).
            message: Error description.
        """
        super().__init__(type, "MazeRenderer", message)


class ConfigError(MazeError):
    """Raised by parse_config for missing keys or invalid values."""

    def __init__(self, type: int, message: str) -> None:
        """Initialise with the ConfigError context.

        Args:
            type: Severity index (see MazeError).
            message: Error description.
        """
        super().__init__(type, "ConfigError", message)


class ExportError(MazeError):
    """Raised by save_to_hex for file I/O failures."""

    def __init__(self, type: int, message: str) -> None:
        """Initialise with the ExportError context.

        Args:
            type: Severity index (see MazeError).
            message: Error description.
        """
        super().__init__(type, "ExportError", message)
