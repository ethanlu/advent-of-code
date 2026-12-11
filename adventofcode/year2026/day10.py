from __future__ import annotations
from adventofcode.common import Solution
from adventofcode.common.grid import Point2D
from adventofcode.common.util import show_dict_grid
from adventofcode.common.graph.search import AStar, P, SearchState, S
from collections import deque
from functools import reduce
from typing import Dict, List


deltas = (Point2D(0, -1), Point2D(1, 0), Point2D(0, 1), Point2D(-1, 0))


class FrozenLake(object):
    def __init__(self, data: List[str]):
        self._maxy = len(data)
        self._maxx = len(data[0])
        self._grid = {}
        self._robots = []
        self._shelters = []

        for y, row in enumerate(data):
            for x, cell in enumerate(row):
                p = Point2D(x, y)
                match cell:
                    case '@':
                        self._robots.append(p)
                        self._grid[p] = '.'
                    case 'S':
                        self._shelters.append(p)
                        self._grid[p] = '.'
                    case _:
                        self._grid[p] = cell

    @property
    def robots(self) -> List[Point2D]:
        return self._robots

    @property
    def shelters(self) -> List[Point2D]:
        return self._shelters

    def show(self) -> None:
        show_dict_grid({(p.x, p.y): v for p, v in self._grid.items()}, self._maxx, self._maxy)

    def position(self, position) -> str:
        return self._grid[position] if position in self._grid else ''


class Day10(Solution):
    def __init__(self, year: str, day: str):
        super().__init__(year, day)
        self._frozen_lakes = []
        data = []
        for line in self._load_input_as_lines():
            if line:
                data.append(line)
            else:
                self._frozen_lakes.append(FrozenLake(data))
                data = []
        self._frozen_lakes.append(FrozenLake(data))

    def part_one(self):
        class ShortestPathSearchState(SearchState):
            def __init__(self, lake: FrozenLake, position: Point2D, destination: Point2D, cost: int):
                super().__init__(f"{str(position)}", 0, cost)
                self._lake = lake
                self._position = position
                self._destination = destination

            @property
            def potential_gain(self) -> int:
                return abs((self._destination - self._position).x) + abs((self._destination - self._position).y)

            def next_search_states(self) -> List[S]:
                states = []
                for d in deltas:
                    p = self._position + d
                    match self._lake.position(p):
                        case '.':
                            states.append(ShortestPathSearchState(self._lake, p, self._destination, self.cost + 1))
                return states
        scores = []
        for fl in self._frozen_lakes:
            print(f"lake has {len(fl.robots)} robots and {len(fl.shelters)} shelters")
            score = 0
            i = 1
            for start, end in zip(fl.robots, fl.shelters):
                astar = AStar(
                    ShortestPathSearchState(fl, start, end, 0),
                    ShortestPathSearchState(fl, end, end, 0)
                )
                best = astar.find_path()
                print(f"\trobot {i} best path : {best.cost}")
                score += best.cost
                i += 1
            print(f"lake total : {score}\n")
            scores.append(score)
        return reduce(lambda t, x: t * x, scores, 1)

    def part_two(self):
        class BroadcastShortestPathSearchState(SearchState):
            def __init__(self, lake: FrozenLake, positions: List[Point2D], heuristic: Dict[Point2D, int], cost: int):
                super().__init__(f"{''.join((str(p) for p in positions))}", 0, cost)
                self._lake = lake
                self._positions = positions
                self._heuristic = heuristic

            @property
            def potential_gain(self) -> int:
                return max([self._heuristic[p] for p in self._positions])

            def next_search_states(self) -> List[S]:
                states = []
                for d in deltas:
                    next_positions = []
                    for p in self._positions:
                        np = p + d
                        if self._lake.position(np) == '.':
                            next_positions.append(np)
                        else:
                            next_positions.append(p)
                    states.append(BroadcastShortestPathSearchState(self._lake, next_positions, self._heuristic, self.cost + 1))
                return states

        scores = []
        for fl in self._frozen_lakes:
            heuristic = {}
            remaining = deque([])
            visited = set()
            for p in fl.shelters:
                heuristic[p] = 0
                visited.add(p)
                remaining.append((p, 0, visited))
            while len(remaining) > 0:
                p, steps_away, visited = remaining.pop()
                for d in deltas:
                    np = p + d
                    if fl.position(np) == '.' and np not in visited:
                        visited.add(np)
                        heuristic[np] = steps_away + 1
                        remaining.append((np, steps_away + 1, visited))
            astar = AStar(
                BroadcastShortestPathSearchState(fl, fl.robots, heuristic, 0),
                BroadcastShortestPathSearchState(fl, fl.shelters, heuristic, 0)
            )
            astar.verbose()
            best = astar.find_path()
            scores.append(best.cost)
            print(f"lake best : {best.cost}")
        return reduce(lambda t, x: t * x, scores, 1)
