from __future__ import annotations
from adventofcode.common import Solution
from adventofcode.common.grid import Point2D
from typing import List, Tuple


class ForestMap(object):
    def __init__(self, data: List[str]):
        self._maxy = len(data)
        self._maxx = len(data[0])
        self._trees = set()
        for y, row in enumerate(data):
            for x, c in enumerate(row):
                if c == '#':
                    self._trees.add(Point2D(x, y))

    def squares(self) -> List[Tuple[Point2D, Point2D, Point2D, Point2D]]:
        squares = []
        for top_left in self._trees:
            for delta in range(1, self._maxx):
                if top_left.x + delta <= self._maxx and top_left.y + delta <= self._maxy:
                    top_right = top_left + Point2D(delta, 0)
                    bottom_left = top_left + Point2D(0, delta)
                    bottom_right = top_left + Point2D(delta, delta)
                    if top_right in self._trees and bottom_left in self._trees and bottom_right in self._trees:
                        squares.append((top_left, top_right, bottom_right, bottom_left))
        return squares

    def rotated_squares(self) -> List[Tuple[Point2D, Point2D, Point2D, Point2D]]:
        rotated_squares = []
        for top_left in self._trees:
            for delta_x in range(1, self._maxx):
                for delta_y in range(1, self._maxy):
                    if top_left.x + delta_x > self._maxx or top_left.y + delta_y > self._maxy:
                        break
                    top_right = top_left + Point2D(delta_x, delta_y)
                    if top_right.x - delta_y > self._maxx or top_right.y + delta_x > self._maxy:
                        break
                    bottom_right = top_right + Point2D(-delta_y, delta_x)
                    if bottom_right.x - delta_x > self._maxx or bottom_right.y - delta_y > self._maxy:
                        break
                    bottom_left = bottom_right + Point2D(-delta_x, -delta_y)
                    if top_right in self._trees and bottom_left in self._trees and bottom_right in self._trees:
                        rotated_squares.append((top_left, top_right, bottom_right, bottom_left))
        return rotated_squares


class Day03(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._fm = ForestMap(self._load_input_as_lines())

    def part_one(self):
        return len(self._fm.squares())

    def part_two(self):
        return len(self._fm.squares()) + len(self._fm.rotated_squares())
