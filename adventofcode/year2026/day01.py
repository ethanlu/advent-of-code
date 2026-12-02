from __future__ import annotations
from adventofcode.common import Solution
from collections import Counter
from functools import reduce


class Day01(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._ids = Counter()
        for x in self._load_input_as_lines():
            self._ids[str(x)] += 1

    def part_one(self):
        return reduce(lambda t, x: int(x[0]) * t, self._ids.most_common(3), 1)

    def part_two(self):
        return reduce(lambda t, x: int(x[0]) * t, self._ids.most_common(len(self._ids.keys()))[-3:], 1)
