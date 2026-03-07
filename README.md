*This project has been created as part of the 42 curriculum by alamliti, jamdah.*

---

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator that builds colorful ASCII mazes in the terminal using multiple algorithms, including DFS, BFS, and Prim’s algorithm.

It reads a configuration file, generates a random maze using the selected algorithm, and renders it in the terminal. Each maze includes a visible “42” pattern in the center when sufficient space is available.

It is designed to be reusable and scalable, and it uses `yield` to stream the animation frame-by-frame.

The maze can optionally be **perfect**, meaning there is exactly one unique path between the entry and exit, or **imperfect**, allowing additional loops.

The generation logic lives in the standalone `mazegen` package, which can be installed
independently with `pip` and reused in other projects.

---

## Instructions

### Requirements

- Python 3.10 or later
- `pip`

### Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

### Run

```bash
make run
# or directly:
python3 a_maze_ing.py config.txt
```

### Debug

```bash
make debug
```

### Lint

```bash
make lint
```

### Clean

```bash
make clean
```

### Build the reusable package

```bash
make package
# produces mazegen-1.0.0-py3-none-any.whl at the project root
```

To install the package in a fresh virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install build
python -m build
pip install dist/mazegen-1.0.0-py3-none-any.whl
```

---

## Configuration file format

The program takes a one argument: config file.
Each line must be a `KEY=VALUE` pair. Lines starting with `#` are ignored.

| Key                | Required | Description                              | Example                  |
|--------------------|----------|------------------------------------------|--------------------------|
| `WIDTH`            | ✅       | Maze width in cells                      | `WIDTH=20`               |
| `HEIGHT`           | ✅       | Maze height in cells                     | `HEIGHT=15`              |
| `ENTRY`            | ✅       | Entry cell coordinates                   | `ENTRY=0,0`              |
| `EXIT`             | ✅       | Exit cell coordinates                    | `EXIT=19,14`             |
| `OUTPUT_FILE`      | ✅       | Path for the hex output file             | `OUTPUT_FILE=maze.txt`   |
| `PERFECT`          | ✅       | Generate a perfect maze (`True`/`False`) | `PERFECT=True`           |
| `SEED`             | ❌       | Seed for reproducibility                 | `SEED=42`                |

**Example `config.txt`:**

```
# A-Maze-ing configuration
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

---

## Maze generation algorithm

Three algorithms are available and selectable from the interactive menu:

| Name  | Class  | Strategy                                                        |
|-------|--------|-----------------------------------------------------------------|
| DFS   | `DFS`  | Depth-first search — long winding corridors, high dead-end count |
| BFS   | `BFS`  | Breadth-first search — shorter, more branched corridors         |
| Prim  | `Prim` | Randomised Prim's — uniform spanning tree, good visual balance  |

### Why these algorithms?

**DFS** was chosen as the default because it produces mazes that feel challenging: long
corridors with many dead ends force the solver to backtrack extensively.

**Prim** was added because its random-frontier selection produces a more visually
uniform distribution of short branches.

**BFS** is included mainly for path-solving: its level-order traversal guarantees the shortest
path from entry to exit when used in.

---

## Reusable module (`mazegen`)

The `mazegen` package exposes `MazeGenerator` as its primary reusable class.
The package is located at the root of this repository and can be built and installed
independently of the main application.

### Install

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Basic usage

```python
from mazegen import MazeGenerator, Solver, DFS, BFS

# Create a 20×15 perfect maze seeded for reproducibility
gen = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    algorithm=DFS,
    perfect=True,
    seed=42,
)

# Generate — consume the event stream to build the internal grid
for _ in gen.generate():
    pass

# Solve — find the shortest path from entry to exit
solver = Solver(entry=gen.entry, exit=gen.exit)
path = solver.find_path(
    gen.maze,
    BFS(gen.width, gen.height, gen.total, 0),
)
# path is a list of (x, y, direction) tuples
print([step for _, _, step in path])

# Access the raw grid
for row in gen.maze:
    for cell in row:
        print(cell.convert_to_hex(), end="")
    print()
```

### Parameters

| Parameter   | Type                        | Description                         |
|-------------|-----------------------------|-------------------------------------|
| `width`     | `int`                       | Number of columns                   |
| `height`    | `int`                       | Number of rows                      |
| `entry`     | `tuple[int, int]`           | Entry cell `(x, y)`                 |
| `exit`      | `tuple[int, int]`           | Exit cell `(x, y)`                  |
| `algorithm` | `type[DFS \| BFS \| Prim]`  | Generation algorithm class          |
| `perfect`   | `bool`                      | Perfect maze if `True` (default)    |
| `seed`      | `int \| None`               | RNG seed (`None` = random each run) |

### Accessing results

- **Grid:** `gen.maze` — a `list[list[Cell]]` where each `Cell` has a `walls` dict (`N`, `E`, `S`, `W` → 1 closed / 0 open) and `convert_to_hex()`.
- **Solution:** `Solver.find_path(maze, algorithm_instance)` → `list[tuple[int, int, str]]`.
- **Log:** `gen.log` — a warning string if the "42" pattern could not fit, otherwise `None`.

> **Note:** The internal `Cell.walls` dict is the native format. The hex output file
> is a separate serialisation step handled by `save_to_hex()`.

---

### What could be improved
- Adding more algorithms, such as Kruskal’s algorithm.

### Tools used
- Python 3.10+, flake8, mypy
- Git for version control and collaboration
