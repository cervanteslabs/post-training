"""Answer extraction and metrics shared by all tasks."""

import re
from collections import Counter, defaultdict

from tasks import TASKS


def extract(text: str) -> str | None:
    """Return what follows the last "Answer:" (or "answer is:"), without markdown or LaTeX wrappers.

    The answer can be on the same line or on the next one. Thinking blocks are ignored.
    """
    text = text.rsplit("</think>", 1)[-1]
    if "<think>" in text:  # the thinking never ended
        return None
    parts = re.split(r"answer(?: is)?\**\s*:", text, flags=re.IGNORECASE)
    if len(parts) == 1:
        return None
    for line in parts[-1].splitlines():
        if answer := _clean(line):
            return answer
    return None


def _clean(line: str) -> str:
    previous = None
    while line != previous:
        previous = line
        line = line.strip(" \t*`$\"'").removesuffix(".")
        line = re.sub(r"^\\(?:boxed|text)\{(.*)\}$", r"\1", line)
    return " ".join(line.split())


def grade(row: dict) -> dict:
    """Add answer, ok and reason to a response. The problem is generated again from its level and seed."""
    task = TASKS[row["task"]]
    answer = extract(row["text"])
    ok, reason = task.score(answer, task.generate(row["level"], row["seed"]))
    if row["truncated"]:
        ok, reason = False, "truncated"
    return row | {"answer": answer, "ok": ok, "reason": reason}


def summarize(rows: list[dict]) -> list[dict]:
    """Compute the metrics of each task and level from the graded responses."""
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        groups[row["task"], row["level"]][row["seed"]].append(row)
    summary = []
    for (task, level), problems in sorted(groups.items()):
        responses = [r for rs in problems.values() for r in rs]
        passed = [sum(r["ok"] for r in rs) for rs in problems.values()]
        samples = len(responses) // len(problems)
        summary.append({
            "task": task,
            "level": level,
            "problems": len(problems),
            "samples": samples,
            "pass@1": sum(passed) / len(responses),
            "pass@k": sum(n > 0 for n in passed) / len(problems),
            "mixed": sum(0 < n < samples for n in passed) / len(problems),
            "tokens": sum(r["tokens"] for r in responses) / len(responses),
            "truncated": sum(r["truncated"] for r in responses) / len(responses),
            "failures": dict(Counter(r["reason"] for r in responses if not r["ok"]).most_common()),
        })
    return summary


def table(summary: list[dict]) -> str:
    """Format the metrics as a markdown table."""
    lines = [
        f"| Task | Level | pass@1 | pass@{summary[0]['samples']} | Mixed | Avg. tokens | Truncated | Failures |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for s in summary:
        failures = ", ".join(f"{reason} {n}" for reason, n in s["failures"].items())
        lines.append(
            f"| {s['task']} | {s['level']} | {s['pass@1']:.1%} | {s['pass@k']:.1%} | {s['mixed']:.1%} "
            f"| {s['tokens']:.0f} | {s['truncated']:.1%} | {failures} |"
        )
    return "\n".join(lines)
