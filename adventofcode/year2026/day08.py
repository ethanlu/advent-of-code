from __future__ import annotations
from adventofcode.common import Solution
from bisect import bisect_left
from typing import List


def step_lengths(start_length: int, max_length: int) -> List[int]:
    lengths = [start_length]
    i = 0
    current_length = start_length
    # the nth element in the list would be storing the length of the password at the nth step
    while current_length < max_length:
        i += 1
        current_length += i
        lengths.append(current_length)
    return lengths


def password_char_at_position(position: int, min_length: int, lengths: List[int]) -> int:
    current_position = position
    while current_position > min_length:
        # bisect_left gives the nth step that yields the nth password with a length that would contain the current position
        step = bisect_left(lengths, current_position)
        # because the nth password is built by taking an offset of n-characters from the password and then flipping it and adding it to the end...we can derive the position
        # that the current position came from...this would be the (n - 1)th password
        current_position = step + lengths[step] - current_position
    return current_position


class Day08(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        t = [line.split(': ')[1] for line in self._load_input_as_lines()]
        self._seed = t[0]
        self._start = int(t[1])
        self._length = int(t[2])

    def part_one(self):
        lengths = step_lengths(len(self._seed), self._start + self._length)
        password = ''
        for i in range(self._length):
            position = password_char_at_position(self._start + i, len(self._seed), lengths)
            password += self._seed[position - 1]
        return password

    def part_two(self):
        offset = 100000000000000
        lengths = step_lengths(len(self._seed), self._start + self._length + offset)
        password = ''
        for i in range(self._length):
            position = password_char_at_position(self._start + i + offset, len(self._seed), lengths)
            password += self._seed[position - 1]
        return password
