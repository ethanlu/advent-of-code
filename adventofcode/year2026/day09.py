from __future__ import annotations
from adventofcode.common import Solution
from adventofcode.common.grid import Point2D
from adventofcode.common.util import show_dict_grid
from typing import List, Tuple


wires = {
    '|': {'cost': 2, 'ie': {'N': 'S', 'S': 'N'}},
    '-': {'cost': 3, 'ie': {'W': 'E', 'E': 'W'}},
    'F': {'cost': 5, 'ie': {'S': 'E', 'E': 'S'}},
    '7': {'cost': 7, 'ie': {'W': 'S', 'S': 'W'}},
    'L': {'cost': 11, 'ie': {'N': 'E', 'E': 'N'}},
    'J': {'cost': 13, 'ie': {'N': 'W', 'W': 'N'}},
}
directions = {
    'N': {'delta': Point2D(0, -1), 'op': 'S', 'iw': {k for k, v in wires.items() if 'S' in v['ie'].values()}},
    'E': {'delta': Point2D(1, 0), 'op': 'W', 'iw': {k for k, v in wires.items() if 'W' in v['ie'].values()}},
    'S': {'delta': Point2D(0, 1), 'op': 'N', 'iw': {k for k, v in wires.items() if 'N' in v['ie'].values()}},
    'W': {'delta': Point2D(-1, 0), 'op': 'E', 'iw': {k for k, v in wires.items() if 'E' in v['ie'].values()}},
}


class IceCreamMainBoard(object):
    def __init__(self, data: List[str]):
        self._maxy = len(data)
        self._maxx = len(data[0])
        self._grid = {}
        self._damaged = set()

        for y, row in enumerate(data):
            for x, cell in enumerate(row):
                p = Point2D(x, y)
                self._grid[p] = cell
                if cell == '.':
                    self._damaged.add(p)

    def _best_wire(self, position: Point2D, deduce: bool = False) -> str:
        egress_constraints = {}
        for k, v in directions.items():
            p = position + v['delta']
            if p not in self._grid or self._grid[p] == '#':
                # neighbor p is out of bounds or is an obstacle....has no ingress
                egress_constraints[k] = ''
                continue
            if p in self._grid and self._grid[p] == '.':
                # neighbor p is damaged tile so no contraints
                continue
            if p in self._grid and v['op'] in wires[self._grid[p]]['ie']:
                # neighbor p is known wire so this direction has an egress constraint
                egress_constraints[k] = k
            else:
                egress_constraints[k] = ''

        candidates = []
        for w, v in wires.items():
            for required_egress, required_value in egress_constraints.items():
                if required_value == '' and required_egress in v['ie']:
                    break
                if required_value != '' and required_egress not in v['ie']:
                    break
            else:
                candidates.append(w)
        if len(candidates) == 1:
            return candidates[0]
        elif deduce:
            # multiple candidate wires exist....see if any of these candidates will cause a loop
            traces = {}
            deduced_candidates = []
            for candidate in candidates:
                egresses = set()
                for egress_direction in wires[candidate]['ie'].values():
                    candidate_position = position + directions[egress_direction]['delta']
                    if self._grid[candidate_position] == '.':
                        # candidate position is not known
                        egresses.add(candidate_position)
                        continue
                    if candidate_position not in traces:
                        traces[candidate_position] = self._trace(candidate_position, directions[egress_direction]['op'])
                    egress_position, steps = traces[candidate_position]
                    egresses.add(egress_position)
                if len(egresses) == 2:
                    deduced_candidates.append(candidate)
            if len(deduced_candidates) == 1:
                return deduced_candidates[0]
        return ''

    def _trace(self, position: Point2D, direction: str) -> Tuple[Point2D, int]:
        p = position
        d = direction
        steps = 0
        while self._grid[p] != '.':
            if self._grid[p] not in wires:
                raise Exception(f"encountered unexpected tile : {self._grid[p]} at {str(p)} and originated from {position} with direction {direction}")
            if d not in wires[self._grid[p]]['ie']:
                raise Exception(f"encountered unexpected ingress : {d} at {str(p)} ({self._grid[p]}) and originated from {position} with direction {direction}")
            p, d = p + directions[wires[self._grid[p]]['ie'][d]]['delta'], directions[wires[self._grid[p]]['ie'][d]]['op']
            steps += 1
        return p, steps

    def repair(self, deduce: bool = False):
        # repair corners
        for corner, position in (('F', Point2D(0, 0)), ('7', Point2D(self._maxx - 1, 0)), ('J', Point2D(self._maxx - 1, self._maxy - 1)), ('L', Point2D(0, self._maxy - 1))):
            if self._grid[position] == '.':
                self._grid[position] = corner
                self._damaged.remove(position)

        # repair neighbors of any known positions
        fixed = {True}
        while fixed:
            fixed = set()
            for position in self._damaged:
                best = self._best_wire(position, deduce)
                if best:
                    self._grid[position] = best
                    fixed.add(position)
            self._damaged = self._damaged - fixed

    def show(self) -> None:
        show_dict_grid({(p.x, p.y): v for p, v in self._grid.items()}, self._maxx, self._maxy)

    def cost(self) -> int:
        return sum([wires[c]['cost'] * (1 + (1000 * p.x) + p.y) for p, c in self._grid.items() if c not in ('.', '#')])


class Day09(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._icmb = IceCreamMainBoard(self._load_input_as_lines())

    def part_one(self):
        self._icmb.repair()
        self._icmb.show()
        return self._icmb.cost()

    def part_two(self):
        self._icmb.repair(True)
        self._icmb.show()
        return self._icmb.cost()
