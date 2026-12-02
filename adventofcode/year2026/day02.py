from __future__ import annotations
from adventofcode.common import Solution
from collections import deque, Counter


colors = {
    'r': 0,
    'o': 1,
    'y': 2,
    'g': 3,
    'b': 4,
    'v': 5
}


def distance(start: str, end: str) -> int:
    match colors[start] < colors[end], colors[start] >= colors[end]:
        case True, False:
            # end does not wrap around, so distance is just difference
            return colors[end] - colors[start]
        case False, True:
            # end wraps around or is equal to start, so need to move at most 6 steps
            return 6 - abs(colors[end] - colors[start])
        case _:
            raise Exception(f"unexpected start, end : {start}, {end}")


class Day02(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._waypoints = self._load_input_as_string()

    def part_one(self):
        steps = 0
        current = 'r'
        for next_current in self._waypoints:
            steps += distance(current, next_current)
            current = next_current
        return steps

    def part_two(self):
        waypoint_counts = Counter(self._waypoints)
        farthest_sequence = deque(list(colors.keys())[1:])
        current = 'r'
        steps = waypoint_counts[current] * 6
        while len(farthest_sequence) > 0:
            next_current = farthest_sequence.pop()
            if waypoint_counts[next_current] > 0:
                steps += distance(current, next_current) + (waypoint_counts[next_current] - 1) * 6
                current = next_current
        return steps
