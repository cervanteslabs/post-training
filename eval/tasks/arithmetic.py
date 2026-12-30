from random import Random

NAME = "arithmetic"
LEVELS = {
    0: (3, "none"),
    1: (3, "one"),
    2: (6, "none"),
    3: (6, "one"),
    4: (6, "isolated"),
    5: (6, "chain"),
}

PROMPT = (
    "¿Cuánto es {a} + {b}? "
    'Termina con una línea que empiece por "Answer:" seguida solo del resultado '
    "en cifras, sin separadores de miles."
)


def carry_columns(digits: int, pattern: str, rng: Random) -> set[int]:
    if pattern == "none":
        return set()
    if pattern == "one":
        return {rng.randrange(digits - 1)}
    if pattern == "isolated":
        return {0, 2, 4}
    if pattern == "chain":
        start = rng.randrange(digits - 3)
        return {start, start + 1, start + 2}
    raise ValueError(pattern)


def generate(level: int, seed: int) -> dict:
    digits, pattern = LEVELS[level]
    rng = Random(f"{NAME}-{level}-{seed}")
    carries = carry_columns(digits, pattern, rng)
    a = b = 0
    for i in range(digits):
        digits_allowed = range(1, 10) if i == digits - 1 else range(10)
        incoming = i - 1 in carries
        if i in carries:
            totals = {9} if incoming else range(10, 19)
        else:
            totals = range(9) if incoming else range(10)
        x, y = rng.choice([(x, y) for x in digits_allowed for y in digits_allowed if x + y in totals])
        a += x * 10**i
        b += y * 10**i
    return {
        "task": NAME,
        "level": level,
        "seed": seed,
        "prompt": PROMPT.format(a=a, b=b),
        "a": a,
        "b": b,
        "solution": a + b,
    }


def score(answer: str | None, problem: dict) -> tuple[bool, str]:
    if not answer:
        return False, "no_answer"
    if not answer.isascii() or not answer.isdecimal():
        return False, "bad_format"
    if answer.lstrip("0") != str(problem["solution"]):
        return False, "wrong"
    return True, "ok"
