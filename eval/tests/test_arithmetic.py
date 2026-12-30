import pytest

from common import grade
from tasks import arithmetic


@pytest.mark.parametrize("level,digits,count", [
    (0, 3, 0), (1, 3, 1), (2, 6, 0), (3, 6, 1), (4, 6, 3), (5, 6, 3),
])
def test_addition(level, digits, count):
    for seed in range(100):
        p = arithmetic.generate(level, seed)
        a, b = p["a"], p["b"]
        assert p["solution"] == a + b
        assert f"{a} + {b}" in p["prompt"]
        assert len(str(a)) == len(str(b)) == len(str(a + b)) == digits
        columns = []
        carry = 0
        for i in range(digits):
            a, x = divmod(a, 10)
            b, y = divmod(b, 10)
            previous = carry
            carry = (x + y + previous) // 10
            if carry:
                columns.append(i)
                if previous:
                    assert x + y == 9
        assert carry == 0
        assert len(columns) == count
        if level == 4:
            assert columns == [0, 2, 4]
        if level == 5:
            assert columns[-1] - columns[0] == 2


def test_default_problems_are_distinct():
    pairs = set()
    for level in arithmetic.LEVELS:
        for seed in range(50):
            p = arithmetic.generate(level, seed)
            pair = tuple(sorted((p["a"], p["b"])))
            assert pair not in pairs
            pairs.add(pair)


@pytest.mark.parametrize("answer,reason", [
    (None, "no_answer"), ("", "no_answer"), ("12", "ok"), ("012", "ok"),
    ("13", "wrong"), ("12 or 13", "bad_format"), ("12.0", "bad_format"),
    ("1,2", "bad_format"), ("2+10", "bad_format"), ("9" * 5000, "wrong"),
])
def test_score(answer, reason):
    assert arithmetic.score(answer, {"solution": 12}) == (reason == "ok", reason)


def test_grade():
    p = arithmetic.generate(5, 4)
    row = {"task": p["task"], "level": 5, "seed": 4, "truncated": False}
    text = f"<think>Answer: 0</think>\nAnswer: {p['solution']}"
    assert grade(row | {"text": text})["ok"]
    assert grade(row | {"text": text, "truncated": True})["reason"] == "truncated"
    assert grade(row | {"text": "No lo sé"})["reason"] == "no_answer"
