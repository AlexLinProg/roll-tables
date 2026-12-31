import random

import pytest

from rolltables.dice import DiceError, roll


class FixedRng:
    """Always rolls the same values in a loop, so results are easy to check."""

    def __init__(self, *values):
        self.values = list(values)
        self.i = 0

    def randint(self, a, b):
        value = self.values[self.i % len(self.values)]
        self.i += 1
        assert a <= value <= b
        return value


def test_plain_numbers():
    assert roll("3") == 3
    assert roll("2+3-1") == 4


def test_simple_dice():
    assert roll("2d6", FixedRng(3, 5)) == 8
    assert roll("d20", FixedRng(17)) == 17
    assert roll("1d8 + 2", FixedRng(4)) == 6


def test_case_and_spaces():
    assert roll("  2D6 +1 ", FixedRng(1, 2)) == 4


def test_math_order_and_brackets():
    assert roll("2+3*4") == 14
    assert roll("(2+3)*4") == 20
    assert roll("(1d4+1)*10", FixedRng(2)) == 30
    assert roll("-2+5") == 3


def test_division_rounds_down():
    assert roll("7/2") == 3
    assert roll("1d6/2", FixedRng(5)) == 2


def test_keep_highest_and_lowest():
    assert roll("4d6kh3", FixedRng(1, 6, 3, 5)) == 14
    assert roll("2d20kl1", FixedRng(15, 4)) == 4


def test_percentile():
    assert roll("d%", FixedRng(42)) == 42
    assert roll("d%", FixedRng(100)) == 100


def test_seeded_rolls_repeat():
    a = [roll("3d6", random.Random(7)) for _ in range(5)]
    b = [roll("3d6", random.Random(7)) for _ in range(5)]
    assert a == b


def test_range_of_results():
    rng = random.Random(1)
    results = {roll("2d6", rng) for _ in range(500)}
    assert results == set(range(2, 13))


@pytest.mark.parametrize("bad", [
    "", "  ", "2d6+", "+", "*2", "(2", "2)", "2d6 3", "d", "2d0", "0d6",
    "1/0", "2d6kh3", "4d6kl0", "5000d6", "fireball",
])
def test_bad_expressions(bad):
    with pytest.raises(DiceError):
        roll(bad, FixedRng(1))
