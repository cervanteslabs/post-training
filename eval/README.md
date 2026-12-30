# Evaluation

Measures how small models do on tasks with verifiable rewards ([issue #3](https://github.com/cervanteslabs/post-training/issues/3)). Problems are generated and checked by code, so there is no dataset to download.

## Run

You need [uv](https://docs.astral.sh/uv/) and an NVIDIA GPU. From this folder:

```bash
uv run --extra vllm python run.py --model Qwen/Qwen3-0.6B --thinking --out results/qwen3-0.6b
```

By default it runs every task and level with 50 problems and 8 responses each. For a quick check:

```bash
uv run --extra vllm python run.py --thinking --tasks paths --levels 1 2 --problems 5 --samples 4 --out results/quick
```

The first run also downloads the model and vLLM (several GB).

The sampling settings come from the model's `generation_config.json`, unless you set `--temperature`, `--top-p` or `--top-k`. For Qwen3 without `--thinking`, its model card recommends `--temperature 0.7 --top-p 0.8`. If the GPU runs out of memory, lower `--max-tokens` or `--gpu-memory`.

It prints a table and saves the metrics (`.json`) and every response (`.jsonl`):

| Column | Meaning |
|---|---|
| pass@1 | Share of correct responses |
| pass@k | Problems with at least one correct response out of k |
| Mixed | Problems with both correct and incorrect responses, where GRPO gets a signal |
| Truncated | Responses cut at `--max-tokens`. They count as incorrect |
| Failures | Why the other responses failed |

Read some of the failed responses before trusting a number. After changing a verifier, score them again without the GPU:

```bash
uv run python rescore.py results/qwen3-0.6b.jsonl
```

## Tasks

| Task | What it asks for | Levels |
|---|---|---|
| [`paths`](tasks/paths.py) | Shortest path in a grid with walls | 0 to 4: paths of 1, 2, 4, 6 and 10 moves |
| [`arithmetic`](tasks/arithmetic.py) | Integer addition in Spanish | 0–1: three digits with zero or one carry. 2–5: six digits with zero, one, three isolated or three chained carries. |

### Addition

Both operands and the result have the same number of digits. Columns are numbered from zero at the units digit. Level 4 produces carries in columns 0, 2 and 4. In level 5 a carry starts in column 0, 1 or 2 and propagates through two columns whose digit pairs each sum to nine. This also produces two adjacent zeros in the result. These zeros are a pattern the model could exploit, so the two levels differ in more than carry propagation.

Use the same `Answer:` marker as the other tasks. Only unsigned decimal digits are accepted after the shared answer extraction step.

```bash
uv run --extra vllm python run.py --tasks arithmetic --thinking --problems 5 --samples 4 --out results/arithmetic-quick
```

## Add a task

Create a file in `tasks/` with these four names and add it to `TASKS` in [`tasks/__init__.py`](tasks/__init__.py):

```python
from random import Random

NAME = "addition"
LEVELS = {1: 1, 2: 2, 3: 4}  # level -> digits


def generate(level: int, seed: int) -> dict:
    rng = Random(f"{NAME}-{level}-{seed}")
    a, b = (rng.randrange(10 ** LEVELS[level]) for _ in range(2))
    prompt = f'What is {a} + {b}? Finish with one line that starts with "Answer:" followed only by the number.'
    return {"task": NAME, "level": level, "seed": seed, "prompt": prompt, "solution": a + b}


def score(answer: str | None, problem: dict) -> tuple[bool, str]:
    if not answer:
        return False, "no_answer"
    if not answer.isdecimal():
        return False, "bad_format"
    return (True, "ok") if int(answer) == problem["solution"] else (False, "wrong")
```

- The same level and seed must always give the same problem, because `rescore.py` generates it again.
- `score` receives the text after the last "Answer:", or `None` if there isn't one.
- Don't put an example answer in the prompt: small models copy it.
- Check what a constant or random answer would score.

Then run the tests:

```bash
uv run pytest
```
