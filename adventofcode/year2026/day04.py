from __future__ import annotations
from adventofcode.common import Solution


def shortest_sequence(s: str) -> int:
    for length in range(1, len(s) + 1):
        # length is shortest sequence if every instruction at length-multiples from a starting position is all the same (unique == 1)
        for position in range(length):
            instructions = s[position::length].replace('?', '')  # wild cards can be ignored
            if len(set(instructions)) > 1:
                # there was more than one instruction found at every length-multiple starting from this position...
                break
        else:
            # all positions had no conflict
            return length
    return len(s)


class Day04(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._barcodes = self._load_input_as_lines()

    def part_one(self):
        total = 0
        for bc in self._barcodes:
            shortest = shortest_sequence(bc)
            print(f"{bc} : {shortest} length")
            total += shortest
        return total

    def part_two(self):
        return shortest_sequence(''.join(self._barcodes))
