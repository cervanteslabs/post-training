from collections import deque

import pytest

from tasks import paths

PROBLEM = {"grid": ["S.X", "X..", "..G"], "length": 4}


@pytest.mark.parametrize("answer, expected", [
    ("right down right down", (True, "ok")),
    ("Right, down, down, right", (True, "ok")),
    ("[right, down, down, right]", (True, "ok")),
    ("R D R D", (True, "ok")),
    ("right down down left right right", (False, "not_shortest")),
    ("right right", (False, "hits_wall")),
    ("up", (False, "leaves_grid")),
    ("right down", (False, "misses_goal")),
    ("right down right down up", (False, "misses_goal")),
    ("S G", (False, "bad_format")),
    ("go right", (False, "bad_format")),
    ("", (False, "no_answer")),
    (None, (False, "no_answer")),
])
def test_score(answer, expected):
    assert paths.score(answer, PROBLEM) == expected


def solve(grid):
    """Solver written apart from the generator, to check that every level can be solved."""
    start = paths.find(grid, "S")
    queue, seen = deque([(start, [])]), {start}
    while queue:
        (r, c), moves = queue.popleft()
        if grid[r][c] == "G":
            return moves
        for name, (dr, dc) in paths.MOVES.items():
            a, b = r + dr, c + dc
            if 0 <= a < len(grid) and 0 <= b < len(grid) and grid[a][b] != "X" and (a, b) not in seen:
                seen.add((a, b))
                queue.append(((a, b), moves + [name]))


@pytest.mark.parametrize("level", paths.LEVELS)
def test_every_problem_has_a_solution(level):
    for seed in range(200):
        problem = paths.generate(level, seed)
        moves = solve(problem["grid"])
        assert len(moves) == paths.LEVELS[level][1]
        assert paths.score(" ".join(moves), problem) == (True, "ok")
