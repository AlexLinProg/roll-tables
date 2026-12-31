from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

from . import dice


class TableError(Exception):
    pass


def slug(name):
    """'Road Encounters' and 'road_encounters' both become 'road-encounters'."""
    name = re.sub(r"[\s_]+", "-", str(name).strip().lower())
    return re.sub(r"-+", "-", name).strip("-")


# "3", "1-2", "01-05", "96-00" (00 means 100), "11+" (11 and more)
_RANGE = re.compile(r"^\s*(\d+)\s*(?:[-\u2013\u2014]\s*(\d+))?\s*(\+)?\s*$")
NO_LIMIT = 10**9


def _range_number(text):
    if len(text) > 1 and set(text) == {"0"}:
        return 10 ** len(text)
    return int(text)


def parse_range(value):
    """Turn a range cell into (low, high)."""
    if isinstance(value, bool):
        raise TableError(f"bad range {value!r}")
    if isinstance(value, int):
        return value, value
    m = _RANGE.match(str(value))
    if not m:
        raise TableError(f"bad range {value!r}, use something like 3 or 1-2")
    low = _range_number(m.group(1))
    high = _range_number(m.group(2)) if m.group(2) else low
    if m.group(3):
        if m.group(2):
            raise TableError(f"bad range {value!r}")
        high = NO_LIMIT
    if low > high:
        raise TableError(f"bad range {value!r}, low end is bigger than high end")
    return low, high


@dataclass
class Entry:
    text: str
    weight: int = 1
    low: int | None = None
    high: int | None = None

    def covers(self, n):
        return self.low is not None and self.low <= n <= self.high


@dataclass
class Table:
    name: str
    entries: list[Entry] = field(default_factory=list)
    roll: str | None = None
    title: str | None = None
    source: str | None = None

    def pick(self, rng=None):
        rng = rng or random
        if not self.entries:
            raise TableError(f"table {self.name!r} is empty")
        if self.roll:
            n = dice.roll(self.roll, rng)
            for entry in self.entries:
                if entry.covers(n):
                    return entry
            raise TableError(f"table {self.name!r} has nothing for {n} on {self.roll}")
        weights = [e.weight for e in self.entries]
        return rng.choices(self.entries, weights=weights)[0]
