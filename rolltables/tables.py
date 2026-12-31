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


@dataclass
class Entry:
    text: str
    weight: int = 1


@dataclass
class Table:
    name: str
    entries: list[Entry] = field(default_factory=list)
    title: str | None = None
    source: str | None = None

    def pick(self, rng=None):
        rng = rng or random
        if not self.entries:
            raise TableError(f"table {self.name!r} is empty")
        weights = [e.weight for e in self.entries]
        return rng.choices(self.entries, weights=weights)[0]
