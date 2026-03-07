"""A-Maze-ing: interactive terminal maze generator and solver.

Entry point of the program. Reads a configuration file, builds and animates
the maze, then enters an interactive menu loop where the user can regenerate,
solve, restyle, and export the maze.

Usage:
    python3 a_maze_ing.py config.txt
"""

from mazegen import (
    MazeGenerator,
    MazeRenderer,
    Solver,
    save_to_hex,
    parse_config,
    print_maze_menu_template,
    print_algo_menu_template,
    COLORS,
    WALLS,
    PATTERN,
    START,
    END,
    SOLID,
    KEYS_COLOR,
    PATH,
    DFS,
    BFS,
    Prim,
    MSGTYPES,
)
import sys


def update_screen(render: MazeRenderer) -> None:
    """Clear the terminal and redraw the current maze state.

    Args:
        render: The active MazeRenderer instance.
    """
    render.clear_screen()
    render.display(0)


def get_algo_choice(
    render: MazeRenderer,
    maze_width: int,
    default: int = 1,
) -> type[Prim] | type[BFS] | type[DFS] | None:
    """Prompt the user to select a maze generation algorithm.

    Loops until the user enters a valid option. Pressing Enter selects the
    default. Choosing option 4 cancels and returns None.

    Args:
        render: Active MazeRenderer, used to redraw the screen each loop.
        maze_width: Maze width in cells, passed to menu for alignment.
        default: Pre-selected option when user presses Enter (1 = DFS).

    Returns:
        The chosen algorithm class (DFS, BFS, or Prim), or None if the user
        chose to go back.
    """
    log = None
    while True:
        # redraw maze before showing the algorithm submenu
        update_screen(render)
        print_algo_menu_template(maze_width)

        # display previous validation error if any
        print(f"\n{log}\n" if log is not None else "")

        algo_choice = input(f"Choice ({default=}): ").strip()

        if algo_choice in ["1", "2", "3", "4", ""]:
            # empty input → fall back to default
            algo_choice = str(default) if algo_choice == "" else algo_choice
            if algo_choice == "4":
                # user wants to cancel — redraw maze and return None
                update_screen(render)
                return None
            break

        # invalid input — store error and loop again
        log = f"{MSGTYPES[3]} Invalid choice! Please enter 1, 2 or 3."

    # map numeric string to algorithm class
    return Prim if algo_choice == "2" else (BFS if algo_choice == "3" else DFS)


def main() -> None:
    """Main entry point for the A-Maze-ing maze generator program.

    Parses the config file, builds the maze and renderer, streams the
    generation animation, then runs the interactive menu loop until the
    user quits.

    Raises:
        SystemExit: On missing CLI argument or unrecoverable error.
    """
    # require exactly one CLI argument: path to the config file
    if len(sys.argv) < 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        sys.exit(1)

    try:
        # parse and validate all config values from the file
        params = parse_config(sys.argv[1])

        # build the initial maze — DFS is used as the default algorithm
        maze: MazeGenerator = MazeGenerator(
            params["WIDTH"],
            params["HEIGHT"],
            params["ENTRY"],
            params["EXIT"],
            DFS,
            params["PERFECT"],
            params["SEED"],
        )

        # solver is created once and reused for all path-finding calls
        solver = Solver(maze.entry, maze.exit)

        # initialise the renderer with all display symbols and colours
        render = MazeRenderer(
            maze.width,
            maze.height,
            maze.entry,
            maze.exit,
            SOLID,              # open/carved cell symbol
            "",                 # open cell colour (none)
            WALLS[0],           # default wall symbol
            COLORS["WHITE"],    # default wall colour
            PATH,               # solution path symbol
            COLORS["GREEN"],    # solution path colour
            PATTERN,            # '42' pattern cell symbol
            COLORS["MAGENTA"],  # pattern colour
            START,              # entry marker symbol
            END,                # exit marker symbol
            COLORS["BG"],       # background colour for entry/exit markers
        )

        path: list[tuple[int, int, str]] | None = None
        show_path = False
        color_id = wall_id = 0  # indices for cycling colours and wall shapes

        # stream the maze generation animation frame by frame
        render.stream_maze(maze.generate())

        # carry any warning produced during generation (e.g. pattern too big)
        log: str | None = maze.log

        # BFS is the default solving algorithm
        algorithm: type[BFS] | type[DFS] | type[Prim] | None = BFS

        # ── interactive menu loop ─────────────────────────────────────────
        while True:
            print_maze_menu_template(show_path, maze.width)
            print(f"\n{log}\n" if log is not None else "")
            log = None  # clear after displaying

            choice = input("Choice: ").strip()

            if choice == "1":
                # let user pick a new algorithm, then regenerate the maze
                algorithm = get_algo_choice(render, maze.width)
                if algorithm is None:
                    continue  # user cancelled

                path = None
                show_path = False

                # create a fresh maze with the newly selected algorithm
                maze = MazeGenerator(
                    params["WIDTH"],
                    params["HEIGHT"],
                    params["ENTRY"],
                    params["EXIT"],
                    algorithm,
                    params["PERFECT"],
                    params["SEED"],
                )
                render.reset()
                render.stream_maze(maze.generate())

            elif choice == "2":
                # toggle solution path visibility
                if not show_path:
                    # ask which algorithm to use for solving
                    algorithm = get_algo_choice(render, maze.width, 3)
                    if algorithm is None:
                        continue

                show_path = not show_path

                if algorithm is not None:
                    # compute and animate the solution path
                    path = solver.find_path(
                        maze.maze,
                        algorithm(maze.width, maze.height, maze.total, 0),
                    )
                    render.stream_path(path, show_path)

            elif choice == "3":
                # cycle wall colour — only available with
                # the default wall shape
                if wall_id:
                    log = (
                        f"{MSGTYPES[0]} "
                        "You can't change the color of the walls"
                    )
                    update_screen(render)
                else:
                    color_id = (color_id + 1) % (len(COLORS) - 4)
                    render.change_wall(COLORS[KEYS_COLOR[color_id]])

            elif choice == "4":
                # cycle through available wall shape/character options
                wall_id = (wall_id + 1) % len(WALLS)
                render.change_wall(WALLS[wall_id], False)

            elif choice == "5":
                # export the maze grid and solution path to a hex file
                if path is None:
                    # solve with BFS if no path has been computed yet
                    path = solver.find_path(
                        maze.maze,
                        BFS(maze.width, maze.height, maze.total, 0),
                    )
                log = save_to_hex(
                    maze.entry,
                    maze.exit,
                    maze.maze,
                    path,
                    params["OUTPUT_FILE"],
                )
                update_screen(render)

            elif choice == "6":
                # quit the program cleanly
                break

            else:
                update_screen(render)
                log = f"{MSGTYPES[3]} Invalid choice! Please try again."

    except Exception as e:
        print(e)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        exit()
