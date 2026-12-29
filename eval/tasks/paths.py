"""Shortest path in a grid with obstacles.

Based on the `shortest_path` task of Reasoning Gym (Apache-2.0,
https://github.com/open-thought/reasoning-gym), with these changes:
- every grid has a solution, so a constant "infeasible" answer earns nothing;
- the level fixes the exact length of the shortest path, not only the grid size;
- a valid path that is not the shortest is reported apart and is not a success;
- the prompt has no example answer, because small models copy it.

Answers that ignore the walls and go straight still solve most of levels 0 and 1, so look at the higher ones too.
"""

import re
from collections import deque
from random import Random

NAME = "paths"
MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
INITIALS = {"u": "up", "d": "down", "l": "left", "r": "right"}

# level -> (grid side, length of the shortest path)
# In level 0 the goal is next to the start: it only checks that the model can read the grid.
LEVELS = {0: (3, 1), 1: (3, 2), 2: (4, 4), 3: (5, 6), 4: (7, 10)}
P_BLOCKED = 0.3

PROMPT = """Find the shortest path from the start to the goal in this grid.

Cells:
S = start
G = goal
. = free cell
X = blocked cell

Grid:
{grid}

You can move up, down, left or right, one cell at a time. You cannot enter blocked cells or leave the grid.

Think step by step if you need to. Then finish with one line that starts with "Answer:" followed by the list of moves in order, separated by spaces. Each move must be one of these four words: up, down, left, right. Do not write cells or coordinates in that line."""


def distance(grid: list, start: tuple, goal: tuple) -> int | None:
    """Length of the shortest path, or None if there is none."""
    queue, seen = deque([(start, 0)]), {start}
    while queue:
        (r, c), d = queue.popleft()
        if (r, c) == goal:
            return d
        for dr, dc in MOVES.values():
            cell = (r + dr, c + dc)
            if (
                0 <= cell[0] < len(grid)
                and 0 <= cell[1] < len(grid[0])
                and cell not in seen
                and grid[cell[0]][cell[1]] != "X"
            ):
                seen.add(cell)
                queue.append((cell, d + 1))
    return None


def find(grid: list, char: str) -> tuple:
    return next((r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == char)


def generate(level: int, seed: int) -> dict:
    """Create a problem. The same level and seed always give the same one."""
    side, length = LEVELS[level]
    rng = Random(f"{NAME}-{level}-{seed}")
    while True:
        grid = [["X" if rng.random() < P_BLOCKED else "." for _ in range(side)] for _ in range(side)]
        start, goal = rng.sample([(r, c) for r in range(side) for c in range(side)], 2)
        grid[start[0]][start[1]], grid[goal[0]][goal[1]] = "S", "G"
        if distance(grid, start, goal) == length:
            break
    rows = [" ".join(row) for row in grid]
    return {
        "task": NAME,
        "level": level,
        "seed": seed,
        "prompt": PROMPT.format(grid="\n".join(rows)),
        "grid": ["".join(row) for row in grid],
        "length": length,
    }


def score(answer: str | None, problem: dict) -> tuple[bool, str]:
    """Return (success, reason) by walking the path. The letters U, D, L and R count as moves too."""
    if not answer:
        return False, "no_answer"
    moves = [INITIALS.get(m, m) for m in re.findall(r"[^\s,\[\]()]+", answer.lower())]
    if not moves or any(m not in MOVES for m in moves):
        return False, "bad_format"
    grid = problem["grid"]
    (r, c), goal = find(grid, "S"), find(grid, "G")
    for m in moves:
        r, c = r + MOVES[m][0], c + MOVES[m][1]
        if not (0 <= r < len(grid) and 0 <= c < len(grid[0])):
            return False, "leaves_grid"
        if grid[r][c] == "X":
            return False, "hits_wall"
    if (r, c) != goal:
        return False, "misses_goal"
    if len(moves) > problem["length"]:
        return False, "not_shortest"
    return True, "ok"
