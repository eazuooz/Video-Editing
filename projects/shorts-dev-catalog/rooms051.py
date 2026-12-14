"""A small, reproducible floor generator for the door matching lesson.

The example treats room centres as tiles. A clear cross through each room
is reserved for movement. Only corner sockets may hold props.
"""
from collections import deque
from random import Random

SIDE = 4
START, EXIT = 0, 15
CELLS = range(SIDE * SIDE)
EAST, SOUTH, WEST, NORTH = 1, 2, 4, 8
DIRECTIONS = ((EAST, 1, 0, WEST), (SOUTH, 0, 1, NORTH),
              (WEST, -1, 0, EAST), (NORTH, 0, -1, SOUTH))


def neighbors(room):
    y, x = divmod(room, SIDE)
    for bit, dx, dy, opposite in DIRECTIONS:
        if 0 <= x + dx < SIDE and 0 <= y + dy < SIDE:
            yield bit, room + dx + SIDE * dy, opposite


def doorway(a, b):
    for bit, room, opposite in neighbors(a):
        if room == b:
            return bit, opposite
    raise ValueError(f"Not neighbours: {a}, {b}")


def connect(layout, a, b):
    bit, opposite = doorway(a, b)
    layout[a] |= bit
    layout[b] |= opposite


def trace(path):
    layout = [0] * len(CELLS)
    for a, b in zip(path, path[1:]):
        connect(layout, a, b)
    return layout


def seams_match(layout):
    if len(layout) != len(CELLS):
        return False
    for i, mask in enumerate(layout):
        inside = 0
        for bit, j, other in neighbors(i):
            inside |= bit
            if bool(mask & bit) != bool(layout[j] & other):
                return False
        if mask & ~inside:
            return False
    return True


def reachable(layout, start=START, exit=EXIT):
    if not seams_match(layout):
        raise ValueError('Mismatched doorway')
    queue = deque([start])
    paths = {start: [start]}
    while queue:
        i = queue.popleft()
        for bit, j, _ in neighbors(i):
            if layout[i] & bit and j not in paths:
                paths[j] = paths[i] + [j]
                queue.append(j)
    return list(paths), paths.get(exit, [])


def broken():
    # The player can see a second lit corridor across the missing link.
    layout = trace([0, 1, 5, 6])
    for a, b in [(10, 14), (14, 15)]:
        connect(layout, a, b)
    return layout


def candidates(masks, incoming, outgoing):
    return [m for m in masks if m & incoming and m & outgoing]


def backtrack_demo():
    # South and east both look possible beyond room 1. The cell below it
    # is reserved for a solid pillar. The first choice has no completion.
    tried = []
    for m in (SOUTH | WEST, WEST | EAST):
        if not m & WEST:
            continue
        options = [n for n in (0,) if bool(n & NORTH) == bool(m & SOUTH)]
        tried.append(dict(atOne=m, below=options))
        if options:
            return tried
    raise ValueError('No compatible pair')


def generate(seed):
    # Every descent has its return entrance. No key, breakable wall or
    # special movement is needed to walk the reserved route.
    rng = Random(seed)
    x = 0
    path = [START]
    for y in range(SIDE):
        stop = SIDE - 1 if y == SIDE - 1 else rng.randrange(SIDE)
        while x != stop:
            x += 1 if stop > x else -1
            path.append(y * SIDE + x)
        if y + 1 < SIDE:
            path.append((y + 1) * SIDE + x)
    layout = trace(path)
    branches = []
    for _ in range(3):
        fringe = [(a, b) for a in CELLS if layout[a] and a != EXIT
                  for _, b, _ in neighbors(a) if not layout[b]]
        if not fringe:
            break
        a, b = rng.choice(fringe)
        connect(layout, a, b)
        branches.append([a, b])
    cells, walked = reachable(layout)
    assert walked == path
    dead_ends = [i for i in cells if i not in path and layout[i].bit_count() == 1]
    hidden = [(sum(1 for _, j, _ in neighbors(i) if layout[j]), i) for i in CELLS if not layout[i]]
    candidate = max(hidden) if hidden else None
    return dict(seed=seed, path=path, masks=layout, branches=branches,
                visited=cells, rewards=dead_ends,
                secretCandidate=candidate[1] if candidate and candidate[0] >= 3 else None,
                corner=[rng.randrange(4) if m else -1 for m in layout])


def walkable(floor):
    # Verify the actual 5x5 floor tiles after decorating each corner.
    tiles = set()
    for i, m in enumerate(floor['masks']):
        if not m:
            continue
        y, x = divmod(i, SIDE)
        cx, cy = 5 * x + 2, 5 * y + 2
        corner = floor['corner'][i]
        if corner not in range(4):
            raise ValueError('Decorations must occupy one of four corner sockets')
        prop = (cx + (-1, 1, 1, -1)[corner], cy + (-1, -1, 1, 1)[corner])
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (cx + dx, cy + dy) != prop:
                    tiles.add((cx + dx, cy + dy))
        for bit, dx, dy, _ in DIRECTIONS:
            if m & bit:
                tiles.add((cx + 2 * dx, cy + 2 * dy))
    return tiles


def tile_path(tiles):
    start, end = (2, 2), (17, 17)
    if start not in tiles or end not in tiles:
        return []
    queue = deque([start])
    paths = {start: [start]}
    while queue:
        p = queue.popleft()
        if p == end:
            return paths[p]
        for _, dx, dy, _ in DIRECTIONS:
            target = (p[0] + dx, p[1] + dy)
            if target in tiles and target not in paths:
                paths[target] = paths[p] + [target]
                queue.append(target)
    return []
