"""Terminal UI helper functions.

Provides the three menu templates and the generation progress bar printed
during maze generation and path-finding.
"""

from mazegen.constants import COLORS, FONT
import sys


def print_generation_status(
    progres: int,
    total: int,
    width: int,
) -> None:
    """Print a progress bar showing maze generation completion.

    Calculates the percentage from progres/total, renders a filled block bar,
    and resets the cursor to the top of the screen when the bar reaches 100%.

    Args:
        progres: Current event count (intentional spelling matches codebase).
        total: Total expected events.
        width: Maze width in cells — used to horizontally centre the bar.

    Example output:
        ╔════════════════════════════════════╗
        ║  🛠️  GENERATING MAZE...       75%  ║
        ║   ██████████████████░░░░░░░░░░░   ║
        ╚════════════════════════════════════╝
    """
    ITALIC = FONT["ITALIC"]
    B = FONT["BOLD"]
    C = COLORS["CYAN"]
    GREEN = COLORS["GREEN"]
    RESET = COLORS["RESET"]

    # clamp progress to [0, 100] to prevent overshooting
    progress = min(100, int((progres / total) * 100))

    bar_width = 30
    filled = int((progress / 100) * bar_width)

    # filled blocks on the left, empty on the right
    bar = "█" * filled + "░" * (bar_width - filled)

    # centre the box based on the maze width (each cell renders as ~4 chars)
    offset = " " * (((width * 4) - 35) // 2)

    menu = (
        f"\n{offset}{C}╔{'═' * 36}╗\n{offset}"
        f"║  {RESET}🛠️  {ITALIC}GENERATING MAZE... {B}{progress:>9}%  {C}║\n"
        f"{offset}║{GREEN}   {bar}   {C}║\n"
        f"{offset}{C}╚{'═' * 36}╝{RESET}"
    )
    print(menu)

    # when complete, move cursor back to top so the maze renders over the bar
    if progress == 100:
        sys.stdout.write("\033[H")


def print_maze_menu_template(
    show_solution: bool = False,
    width: int = 10,
) -> None:
    """Print the main interactive menu for the maze application.

    Option 2 dynamically shows 'SHOW' or 'HIDE' depending on whether the
    solution path is currently visible.

    Args:
        show_solution: If True, display 'HIDE'; if False, display 'SHOW'.
        width: Maze width in cells — used to horizontally centre the menu.
    """
    ITALIC = FONT["ITALIC"]
    BOLD = FONT["BOLD"]
    B = COLORS["BLUE"]
    R = COLORS["RESET"]

    # toggle label for the solution visibility option
    state = "HIDE" if show_solution else "SHOW"
    offset = " " * (((width * 4) - 35) // 2)

    menu = (
        f"\n{offset}{B}╔════════════ {R}{BOLD}MAZE MENU{B} ═════════════╗\n"
        f"{offset}║   {R}1. 🔄 {ITALIC}RE-GENERATE MAZE           {B}║\n"
        f"{offset}║   {R}2. 🧩 {ITALIC}{BOLD}{state}{R} SOLUTION  {B:>17}║\n"
        f"{offset}║   {R}3. 🎨 {ITALIC}CHANGE COLOR OF WALLS      {B}║\n"
        f"{offset}║   {R}4. 🧱 {ITALIC}CHANGE SHAPE OF WALLS      {B}║\n"
        f"{offset}║   {R}5. 💾 {ITALIC}SAVE TO HEX FILE           {B}║\n"
        f"{offset}║   {R}6. ❌ {ITALIC}QUIT                       {B}║\n"
        f"{offset}╚════════════════════════════════════╝{R}"
    )
    print(menu)


def print_algo_menu_template(width: int = 10) -> None:
    """Print the algorithm selection submenu.

    Displays the three available generation algorithms and a back option.
    The menu is horizontally centred based on the maze width.

    Args:
        width: Maze width in cells — used for horizontal alignment.
    """
    ITALIC = FONT["ITALIC"]
    BOLD = FONT["BOLD"]
    C = COLORS["CYAN"]
    RESET = COLORS["RESET"]

    offset = " " * (((width * 4) - 35) // 2)

    menu = (
        "\n"
        f"{offset}{C}╔{'═'*12} {RESET}{BOLD}ALGORITHM {C}{'═'*13}╗\n"
        f"{offset}║ {RESET}  1. 🌲 {ITALIC}DFS{RESET}     {C}{' '*19}║\n"
        f"{offset}║ {RESET}  2. 🕸️  {ITALIC}PRIM{RESET}   {C}{' '*20}║\n"
        f"{offset}║ {RESET}  3. 🚀 {ITALIC}BFS{RESET}     {C}{' '*19}║\n"
        f"{offset}║ {RESET}  4. ↩️  {ITALIC}BACK{RESET}   {C}{' '*20}║"
        f"\n{offset}╚{'═'*36}╝{RESET}"
    )
    print(menu)
