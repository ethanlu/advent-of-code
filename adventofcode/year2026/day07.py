from __future__ import annotations
from adventofcode.common import Solution
from adventofcode.common.grid import Point2D
from collections import deque
from fractions import Fraction
from typing import List

import re


is_at_regex = re.compile(r"^([A-Z]+) is at (\d+),(\d+)$")
is_from_regex = re.compile(r"^([A-Z]+) is ([+\-]\d+),([+\-]\d+) from ([A-Z]+)$")
is_between_regex = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


class InstructionResolver(object):
    def __init__(self, data: List[str]):
        self._data = data
        self._locations = {}
        self._instructions = {}
        self._reversed_instructions = {}
        for line in self._data:
            match is_at_regex.match(line), is_from_regex.match(line), is_between_regex.match(line):
                case m, None, None:
                    self._locations[m.groups()[0]] = Point2D(int(m.groups()[1]), int(m.groups()[2]))
                case None, m, None:
                    self._instructions[m.groups()[0]] = (
                        self._resolve_from,
                        (m.groups()[3], ),
                        (m.groups()[0], m.groups()[3], Point2D(int(m.groups()[1]), int(m.groups()[2])))
                    )
                case None, None, m:
                    self._instructions[m.groups()[0]] = (
                        self._resolve_between,
                        (m.groups()[1], m.groups()[2]),
                        (m.groups()[0], m.groups()[1], m.groups()[2])
                    )
                case _:
                    raise Exception(f"unrecognized pattern : {line}")

    def _resolve_from(self, a: str, b: str, delta: Point2D):
        self._locations[a] = self._locations[b] + delta

    def _resolve_between(self, a: str, b: str, c: str):
        self._locations[a] = Point2D((self._locations[b] + self._locations[c]).x // 2, (self._locations[b] + self._locations[c]).y // 2)

    def shovel(self) -> Point2D:
        if 'SHOVEL' not in self._locations:
            remaining = deque(self._instructions.values())
            while len(remaining) > 0 and 'SHOVEL' not in self._locations:
                resolver, required, parameters = remaining.popleft()
                if all(p in self._locations for p in required):
                    resolver(*parameters)
                else:
                    remaining.append((resolver, required, parameters))
        return self._locations['SHOVEL']

    def x(self) -> Point2D:
        # solution from : https://topaz.github.io/paste/#XQAAAQCeBwAAAAAAAAARiEJHiiMzw3cPM/1Vl+2nx/DqKkM2yi+HVdpp+qLh9J+V6t68wVys95AFxmNjzS6+9MBgvImkFzjLCcprDzVJqcJF4tDUYNjn7l5o8wd08rwA/Z+2oQbXiqVpWFcIeWnV9raPTTj3lRfdJLF079qmagZhXgddTIo4qBzEOXtiAjYxLICvXF/UQAZCBttAcJJbFS7uKbiYO6YQtB9BkJ9b3Wrtra7jEDiI0cfLEq8dV6GCUSgfIRX/0j4sqd7/53Bfg1ZkuVnfUVOh11Pm9FhRHelqjJDuUwKahHxIKH5L3wqgPq01bGxRuYRBMxCuAKOEwCLp1HD0fR7qCK/xKNDp5KCEToMXRl6I+9qafNU7VpJHQeWQXV5EzNWWQotzEEGZZHrbdEVhcloARKLPyVbaPZ4QKrGXrKfmp4Id2XRrm+uIC7t50KnEepzYxVGtPD3r7d3mcHKanb/+yG5K4JhxvVy1q4FT5rJZtHqnRQuMoFKxcmiA6FaL8NKDWugzRM4m4YJTy7k/Xa7+H0ZgZ9cxkPcqO+DoqxTTBXjUkRZhSPkHs46Ya67zCJUjyTSgXu/YGjyL/UjmkXi6bNsIM1Rl+t3HlhVcVCjlYpSnaXGhiZMcZs6wGuLrPTm9WiFVYm+GpskavFhqo/02y9jQdkbfe8BolU8ziRe/S2WwAfRtRYboG/y5V39NILur/F+CVqTyJbysC9JYvFk01sJ91EchSpYq2HVqOoe4VNRFvis5Z/lPAyGGw00fRD33/nHa6afetPn4JlcB1Zb8HYjjMtfJG2XaqJvZTXRieunboxgSRHoamEc39X+LOfwOz6aSB+B5MD3MOw5530FtZ0VM9FKmCnIK7FhX3f1rZ3QPIYjjgcI37hYUeGYA6sFTZkZis+wb3oOxtlHYXfPlrlwr7UixO804tW7/RZP0hb5ls6w6zhXF+S8+BOE9CnkKkOVtvcpdtRRfuMIMaUH5S+gUGf/8yIXf
        def reduce_equation(row, x, y):
            for pivot, (other, ox, oy) in pivots.items():
                if pivot not in row:
                    continue
                factor = row[pivot]
                for name, coefficient in other.items():
                    row[name] = row.get(name, 0) - factor * coefficient
                    if row[name] == 0:
                        del row[name]
                x -= factor * ox
                y -= factor * oy
            return row, x, y
        def add_equation(row, x, y):
            row = {
                name: Fraction(coefficient)
                for name, coefficient in row.items()
                if coefficient
            }
            row, x, y = reduce_equation(
                row, Fraction(x), Fraction(y)
            )
            if not row:
                if x or y:
                    raise ValueError("Inconsistent equations")
                return
            pivot = next(iter(row))
            factor = row[pivot]
            row = {
                name: coefficient / factor
                for name, coefficient in row.items()
            }
            pivots[pivot] = (row, x / factor, y / factor)
        pivots = {}
        for line in self._data:
            name, instruction = line.strip().split(' is ')
            match instruction.split():
                case ['at', coords]:
                    x, y = map(int, coords.split(','))
                    add_equation({name: 1}, x, y)
                case [offset, 'from', reference]:
                    dx, dy = map(int, offset.split(','))
                    row = {name: 1}
                    row[reference] = row.get(reference, 0) - 1
                    add_equation(row, dx, dy)
                case ['between', a, 'and', b]:
                    row = {name: 2}
                    row[a] = row.get(a, 0) - 1
                    row[b] = row.get(b, 0) - 1
                    add_equation(row, 0, 0)
        remaining, x, y = reduce_equation(
            {'X': Fraction(1)}, Fraction(0), Fraction(0)
        )
        return Point2D(-x, -y)


class Day07(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._ir = InstructionResolver(self._load_input_as_lines())

    def part_one(self):
        return f"{self._ir.shovel().x},{self._ir.shovel().y}"

    def part_two(self):
        return f"{self._ir.x().x},{self._ir.x().y}"
