from __future__ import annotations
from adventofcode.common import Solution
from adventofcode.common.range import Interval
from typing import List

import math
import re


add_re = re.compile(r"^acc = acc \+ (-?\d+)$")
subtract_re = re.compile(r"^acc = (-?\d+) \- acc$")
condition_re = re.compile(r"acc ([<>]) (-?\d+)")


def add(v):
    def inner(acc):
        if isinstance(acc, Interval):
            return Interval(acc.left + v, acc.right + v)
        else:
            return acc + v
    return inner


def subtract(v):
    def inner(acc):
        if isinstance(acc, Interval):
            return Interval(float(v - acc.right), float(v - acc.left))
        else:
            return v - acc
    return inner


def less_than(v):
    def inner(acc):
        if isinstance(acc, Interval):
            ti, fi = None, None
            if acc.left < v:
                ti = Interval(float(acc.left), float(min(acc.right, v - 1)))
            if acc.right >= v:
                fi = Interval(float(max(acc.left, v)), float(acc.right))
            return ti, fi
        else:
            return acc < v
    return inner


def greater_than(v):
    def inner(acc):
        if isinstance(acc, Interval):
            ti, fi = None, None
            if acc.right > v:
                ti = Interval(float(max(acc.left, v + 1)), float(acc.right))
            if acc.left <= v:
                fi = Interval(float(acc.left), float(min(acc.right, v)))
            return ti, fi
        return acc > v
    return inner


class Accumulator(object):
    def __init__(self, data: List[str]):
        self._data = data
        self._instructions = []
        for line in data:
            t = line.split(' if ')
            match add_re.match(t[0]), subtract_re.match(t[0]):
                case im, None:
                    f = add(int(im.group(1)))
                case None, im:
                    f = subtract(int(im.group(1)))
                case _:
                    raise Exception(f"unrecognized instruction : {line}")
            c = None
            if len(t) > 1:
                cm = condition_re.match(t[1])
                if cm.group(1) == '>':
                    c = greater_than(int(cm.group(2)))
                else:
                    c = less_than(int(cm.group(2)))
            self._instructions.append((f, c))

    def run(self, value: int) -> int:
        acc = value
        for f, c in self._instructions:
            if c is None or c(acc):
                acc = f(acc)
        return acc

    def run_interval(self, target: int, value: Interval) -> int:
        acc = {str(value): [value, 1]}
        for i, (f, c) in enumerate(self._instructions):
            new_acc = {}
            for k, (interval, count) in acc.items():
                if c is None:
                    true_interval, false_interval = f(interval), None
                else:
                    true_interval, false_interval = c(interval)
                    if true_interval is not None:
                        true_interval = f(true_interval)

                if true_interval is not None:
                    if str(true_interval) not in new_acc:
                        new_acc[str(true_interval)] = [true_interval, count]
                    else:
                        new_acc[str(true_interval)][1] += count
                if false_interval is not None:
                    if str(false_interval) not in new_acc:
                        new_acc[str(false_interval)] = [false_interval, count]
                    else:
                        new_acc[str(false_interval)][1] += count
            acc = new_acc
        return sum((count if interval.contains(float(target)) else 0 for interval, count in acc.values()))


class Day11(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._a = Accumulator(self._load_input_as_lines())

    def part_one(self):
        return self._a.run(2026)

    def part_two(self):
        return self._a.run_interval(2026, Interval(-math.inf, math.inf))
