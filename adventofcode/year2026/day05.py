from __future__ import annotations
from adventofcode.common import Solution
from collections import deque
from itertools import product
from typing import Callable, List, Tuple


class FancyMicrowave(object):
    def __init__(self, data: List[str]):
        self._value = 0
        self._buttons = []
        for button in data:
            button = button[1:-1]
            match button:
                case 'bksp':
                    self._buttons.append((self.backspace, []))
                case 'oct':
                    self._buttons.append((self.oct, []))
                case _:
                    match button[0]:
                        case '*':
                            self._buttons.append((self.multiply, [button[1:]]))
                        case '/':
                            self._buttons.append((self.divide, [button[1:]]))
                        case _:
                            t = button.split('->')
                            if len(t) == 1:
                                self._buttons.append((self.append, [button]))
                            else:
                                self._buttons.append((self.replace, [t[0], t[1]]))

    @property
    def display(self) -> str:
        return str(self._value) if self._value else '0'

    @display.setter
    def display(self, value: str) -> None:
        self._value = int(value)

    @property
    def buttons(self) -> List[Tuple[Callable, List[str]]]:
        return self._buttons

    def reset(self) -> None:
        self._value = 0

    def append(self, a: str) -> None:
        self._value = (self._value * 10) + int(a)

    def multiply(self, a: str) -> None:
        self._value *= int(a)

    def divide(self, a: str) -> None:
        self._value //= int(a)

    def replace(self, a: str, b: str) -> None:
        self._value = int(str(self._value).replace(a, b))

    def oct(self) -> None:
        self._value = int(str(oct(self._value))[2:])

    def backspace(self) -> None:
        t = str(self._value)[:-1]
        self._value = int(t) if t else 0


class Day05(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._fm = FancyMicrowave(self._load_input_as_string().split(' '))

    def part_one(self):
        numbers = set()
        for n in range(4):
            print(f"{n} button presses:")
            for button_sequence in product(self._fm.buttons, repeat=n):
                sequence = []
                self._fm.reset()
                for button, parameters in button_sequence:
                    button(*parameters)
                    sequence.append(f"{button.__name__}{parameters}")
                if self._fm.display not in numbers:
                    numbers.add(self._fm.display)
                    print(f"\t{self._fm.display}: {sequence} ")
        return sum([int(n) for n in numbers])

    def part_two(self):
        remaining = deque(['0'])
        numbers = {'0'}
        while len(remaining) > 0:
            starting_value = remaining.pop()
            for button, parameters in self._fm.buttons:
                self._fm.display = starting_value
                button(*parameters)
                if len(self._fm.display) < 5 and self._fm.display not in numbers:
                    numbers.add(self._fm.display)
                    remaining.append(self._fm.display)
        return sum([int(n) for n in numbers])
