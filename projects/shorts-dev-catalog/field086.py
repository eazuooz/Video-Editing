"""One shared destination on a four-neighbour grid. Distances count steps."""
from collections import deque
from dataclasses import dataclass
from math import dist

Point = tuple[int, int]
GOAL = (10, 6)
START = (5, 6)
GATE = (6, 1)
SHIFT = (3, 3)


@dataclass(frozen=True)
class Yard:
    width: int = 13
    height: int = 9
    walls: frozenset[Point] = frozenset((6, z) for z in range(9) if z != 1)

    def free(self, p):
        x, z = p
        return 0 <= x < self.width and 0 <= z < self.height and p not in self.walls

    def near(self, p):
        x, z = p
        for q in [(x+1,z), (x,z+1), (x-1,z), (x,z-1)]:
            if self.free(q):
                yield q


def search(yard, start, stop=None):
    if not yard.free(start):
        raise ValueError("Blocked start")
    todo = deque([start])
    cost = {start: 0}
    expanded = []
    while todo:
        p = todo.popleft()
        expanded.append(p)
        if p == stop:
            break
        for q in yard.near(p):
            if q not in cost:
                cost[q] = cost[p] + 1
                todo.append(q)
    return cost, expanded


def field(yard, goal=GOAL):
    d, visits = search(yard, goal)
    arrows = {}
    for p, steps in d.items():
        if steps:
            arrows[p] = next(q for q in yard.near(p) if d.get(q) == steps-1)
    return d, arrows, visits


def follow(yard, edges, p, goal=GOAL):
    route = [p]
    visited = {p}
    while p != goal:
        q = edges.get(p)
        if q is None or q not in yard.near(p) or q in visited:
            raise ValueError("No valid continuation")
        p = q
        route.append(p)
        visited.add(p)
    return route


def experiment():
    yard = Yard()
    d, arrows, order = field(yard)
    assert len(order) == len(set(order)) == len(d) == 109
    assert len(arrows) == len(d)-1
    for p in d:
        route = follow(yard, arrows, p)
        assert len(route)-1 == search(yard, p, GOAL)[0][GOAL] == d[p]
        assert all(d[a] == d[b]+1 for a,b in zip(route, route[1:]))
    path = follow(yard, arrows, START)
    assert GATE in path and dist(path[1], GOAL) > dist(path[0], GOAL)
    shifted = follow(yard, arrows, SHIFT)
    nearby = (9, 6)
    _, single = search(yard, nearby, GOAL)
    starts = [(x,z) for x in range(1,6) for z in range(4,8)]
    total = sum(len(search(yard, p, GOAL)[1]) for p in starts)
    reads = sum(d[p] for p in starts)
    other = Yard(walls=yard.walls | {GATE})
    blocked = field(other)[0]
    assert START not in blocked
    return dict(visited=len(d), directions=len(arrows), steps=d[START], startPath=path,
                afterPush=shifted, nearVisits=len(single), agents=len(starts),
                separateVisits=total, arrowReads=reads, closedVisits=len(blocked))
