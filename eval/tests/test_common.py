import pytest

from common import extract, grade, summarize, table
from tasks import TASKS


@pytest.mark.parametrize("text, answer", [
    ("Go.\nAnswer: right down", "right down"),
    ("**Answer:** right down.", "right down"),
    ("**Answer: 12**", "12"),
    ("### **Final Answer:**\n\n**12**", "12"),
    ("So the final answer is:\n\n**12**.", "12"),
    ("Answer:\nAnswer: 12", "12"),
    ("Answer: 11\nWait.\nAnswer: 12", "12"),
    ("Answer: $\\boxed{\\text{red}}$", "red"),
    ("Answer: \\boxed{\\frac{1}{2}}", "\\frac{1}{2}"),
    ("Answer: 3.5", "3.5"),
    ("Answer: -0.25.", "-0.25"),
    ("Answer: 1,250", "1,250"),
    ("<think>\nAnswer: 11\n</think>\n\nAnswer: 12", "12"),
    ("<think>\nAnswer: 11", None),
    ("It is 12", None),
    ("Answer:", None),
])
def test_extract(text, answer):
    assert extract(text) == answer


@pytest.mark.parametrize("task", TASKS.values(), ids=TASKS)
def test_task_interface(task):
    for level in task.LEVELS:
        problem = task.generate(level, 0)
        assert problem == task.generate(level, 0)
        assert (problem["task"], problem["level"], problem["seed"]) == (task.NAME, level, 0)
        assert problem["prompt"]
        assert task.score(None, problem)[0] is False


def test_truncated_responses_fail():
    row = {"task": "paths", "level": 0, "seed": 0, "tokens": 10}
    hits = [r for m in ("up", "down", "left", "right")
            if (r := grade(row | {"truncated": False, "text": f"Answer: {m}"}))["ok"]]
    assert len(hits) == 1
    assert grade(hits[0] | {"truncated": True})["reason"] == "truncated"


def test_summary():
    def row(seed, ok):
        return {"task": "paths", "level": 1, "seed": seed, "ok": ok, "reason": "x", "tokens": 10, "truncated": False}

    rows = [row(0, True), row(0, True), row(1, True), row(1, False), row(2, False), row(2, False)]
    (s,) = summarize(rows)
    assert (s["pass@1"], s["pass@k"], s["mixed"]) == (0.5, 2 / 3, 1 / 3)
    assert "| paths | 1 | 50.0% | 66.7% | 33.3% | 10 | 0.0% | x 3 |" in table([s])
