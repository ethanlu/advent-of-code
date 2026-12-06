from __future__ import annotations
from adventofcode.common import Solution
from adventofcode.common.grid import Point2D
from functools import reduce
from typing import Dict, List, Set


class LightGrid(object):
    def __init__(self, data: List[str]):
        self._center_light = None
        self._corner_lights = []
        self._lights = {}
        for line in data:
            source, targets = line.split('-')
            source = int(source)
            targets = [int(t) for t in targets.split(',')]
            if source not in self._lights:
                self._lights[source] = set()
            for target in targets:
                if target not in self._lights:
                    self._lights[target] = set()
                self._lights[source].add(target)
                self._lights[target].add(source)

    @property
    def center_light(self) -> int:
        if self._center_light is None:
            edges = set()
            remaining = list(self._lights.keys())
            # to find center of all lights, keep removing lights that are at the current edge by counting connections until only 1 is left
            while len(remaining) > 1:
                next_remaining = []
                new_edges = set()
                for light in remaining:
                    if len(self._lights[light]) < 4 or (self._lights[light] & edges):
                        # current light has connections less than 4 or it is has connections that were already identified to be an edge from previous iteration
                        new_edges.add(light)
                    else:
                        next_remaining.append(light)
                remaining = next_remaining
                edges = edges | new_edges
            self._center_light = remaining[0]
        return self._center_light

    @property
    def corner_lights(self) -> List[int]:
        if not self._corner_lights:
            for light, neighbors in self._lights.items():
                if len(neighbors) == 2:
                    self._corner_lights.append(light)
        return self._corner_lights

    def distance(self, source: int, target: int) -> int:
        steps = 0
        remaining = {source}
        visited = {source}
        reached = False
        while not reached and len(remaining) > 0:
            next_remaining = set()
            for current in remaining:
                next_remaining = next_remaining | self._lights[current]
                visited.add(current)
            steps += 1
            remaining = next_remaining - visited
            reached = target in remaining
        return steps if reached else -1


class Day06(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._lg = LightGrid(self._load_input_as_lines())

    def part_one(self):
        return self._lg.center_light

    def part_two(self):
        def trilaterate(target: int, reference_lights: Dict[int, Point2D]) -> Set[Point2D]:
            possible_positions = {light: set() for light in reference_lights.keys()}
            for source, position in reference_lights.items():
                steps = self._lg.distance(source, target)
                for x in range(steps + 1):
                    y = steps - x
                    possible_positions[source].add(position + Point2D(x, y))
                    possible_positions[source].add(position + Point2D(x, -y))
                    possible_positions[source].add(position + Point2D(-x, y))
                    possible_positions[source].add(position + Point2D(-x, -y))
            return reduce(lambda triangulated, current: triangulated & current, possible_positions.values())

        target = 2026
        found_position = None
        # because the 2d grid with manhattan distances, 3 positions is not always enough to trilaterate an exact position. so, we add a 4th position by using one of the corners
        for corner in self._lg.corner_lights:
            references = {
                1: Point2D(47, 30),
                2: Point2D(29, 59),
                3: Point2D(56, 35)
            }
            for candidate_corner_position in trilaterate(corner, references):
                references[corner] = candidate_corner_position
                positions = trilaterate(target, references)
                if len(positions) == 1:
                    found_position = positions.pop()
                    print(f"when corner light {corner} is at {candidate_corner_position}, then trilateration finds light {target} at {found_position}")
                    break
            if found_position:
                break
        return f"{found_position.x},{found_position.y}"
