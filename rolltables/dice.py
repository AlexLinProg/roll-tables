import random
import re


class DiceError(ValueError):
    pass


_TOKEN = re.compile(r"(\d*)d(\d+)|\d+|[-+]")


def _tokenize(text):
    tokens = []
    pos = 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        m = _TOKEN.match(text, pos)
        if not m:
            raise DiceError(f"bad dice expression {text!r} at {text[pos:]!r}")
        tokens.append(m)
        pos = m.end()
    return tokens


def _roll_dice(m, rng):
    count = int(m.group(1)) if m.group(1) else 1
    sides = int(m.group(2))
    if count < 1 or sides < 1:
        raise DiceError(f"bad dice {m.group(0)!r}")
    return sum(rng.randint(1, sides) for _ in range(count))


def roll(expr, rng=None):
    """Roll something like 2d6+3 and return the total."""
    rng = rng or random
    tokens = _tokenize(expr.strip().lower())
    if not tokens:
        raise DiceError("empty dice expression")

    total = 0
    sign = 1
    expect_value = True
    for m in tokens:
        tok = m.group(0)
        if tok in "+-":
            if not expect_value:
                sign = 1 if tok == "+" else -1
                expect_value = True
                continue
            raise DiceError(f"unexpected {tok!r} in {expr!r}")
        if not expect_value:
            raise DiceError(f"missing + or - before {tok!r} in {expr!r}")
        value = _roll_dice(m, rng) if m.group(2) else int(tok)
        total += sign * value
        expect_value = False
    if expect_value:
        raise DiceError(f"unexpected end of {expr!r}")
    return total
