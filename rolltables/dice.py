import random
import re


class DiceError(ValueError):
    pass


MAX_DICE = 1000

_TOKEN = re.compile(r"(\d*)d(\d+|%)(?:(kh|kl)(\d+))?|\d+|[-+*/()]")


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


class _Parser:
    # expr   := term (("+" | "-") term)*
    # term   := factor (("*" | "/") factor)*
    # factor := "-" factor | "(" expr ")" | dice | number

    def __init__(self, text, rng):
        self.text = text
        self.tokens = _tokenize(text.strip().lower())
        self.i = 0
        self.rng = rng

    def peek(self):
        if self.i < len(self.tokens):
            return self.tokens[self.i].group(0)
        return None

    def take(self):
        m = self.tokens[self.i]
        self.i += 1
        return m

    def parse(self):
        if not self.tokens:
            raise DiceError("empty dice expression")
        value = self.expr()
        if self.peek() is not None:
            raise DiceError(f"unexpected {self.peek()!r} in {self.text!r}")
        return value

    def expr(self):
        value = self.term()
        while self.peek() in ("+", "-"):
            op = self.take().group(0)
            rhs = self.term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def term(self):
        value = self.factor()
        while self.peek() in ("*", "/"):
            op = self.take().group(0)
            rhs = self.factor()
            if op == "*":
                value = value * rhs
            elif rhs == 0:
                raise DiceError(f"division by zero in {self.text!r}")
            else:
                # rounds down, like most tabletop rules
                value = value // rhs
        return value

    def factor(self):
        tok = self.peek()
        if tok is None:
            raise DiceError(f"unexpected end of {self.text!r}")
        if tok == "-":
            self.take()
            return -self.factor()
        if tok == "(":
            self.take()
            value = self.expr()
            if self.peek() != ")":
                raise DiceError(f"missing ) in {self.text!r}")
            self.take()
            return value
        m = self.take()
        if m.group(2) is not None:
            return self.dice(m)
        if tok.isdigit():
            return int(tok)
        raise DiceError(f"unexpected {tok!r} in {self.text!r}")

    def dice(self, m):
        count = int(m.group(1)) if m.group(1) else 1
        sides = 100 if m.group(2) == "%" else int(m.group(2))
        if count < 1 or sides < 1:
            raise DiceError(f"bad dice {m.group(0)!r}")
        if count > MAX_DICE:
            raise DiceError(f"too many dice in {m.group(0)!r}, max is {MAX_DICE}")
        rolls = [self.rng.randint(1, sides) for _ in range(count)]
        if m.group(3):
            # 4d6kh3 - keep 3 highest, 2d20kl1 - keep the lowest
            keep = int(m.group(4))
            if keep < 1 or keep > count:
                raise DiceError(f"can't keep {keep} of {count} dice in {m.group(0)!r}")
            rolls = sorted(rolls, reverse=m.group(3) == "kh")[:keep]
        return sum(rolls)


def roll(expr, rng=None):
    """Roll something like 2d6+3 or (1d4+1)*10 and return the total."""
    return _Parser(expr, rng or random).parse()
