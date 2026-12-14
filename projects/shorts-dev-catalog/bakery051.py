"""Check the actual tiles, including a locked delivery door and a key."""
from collections import deque
from rooms051 import DIRECTIONS, generate, walkable

ENTRY = (2, 2)
FINISH = (17, 17)
CRATE = (12, 4)
CORNER = (13, 3)
LOCK = (14, 17)
UNREACHABLE_KEY = (16, 17)
SIDE_KEY = (2, 7)


def room_tiles(blocked):
    tiles = walkable(generate(5))
    tiles.remove(CRATE if blocked else CORNER)
    return tiles


def flood(tiles):
    """Arrival order gives the front of the colour in the Unity demonstration."""
    if ENTRY not in tiles:
        return {}
    depth = {ENTRY: 0}
    pending = deque([ENTRY])
    while pending:
        u = pending.popleft()
        for _, dx, dy, _ in DIRECTIONS:
            v = (u[0] + dx, u[1] + dy)
            if v in tiles and v not in depth:
                depth[v] = depth[u] + 1
                pending.append(v)
    return depth


def deliver(tiles, key):
    """A state includes possession. Visiting a junction with the key is new."""
    if not {ENTRY, FINISH, key, LOCK} <= tiles or key == LOCK:
        raise ValueError('Check the door and key sockets')
    start = (ENTRY, key == ENTRY)
    before = {start: None}
    pending = deque([start])
    while pending:
        pos, has_key = current = pending.popleft()
        if pos == FINISH:
            route = []
            while current is not None:
                route.append(current)
                current = before[current]
            return route[::-1]
        for _, dx, dy, _ in DIRECTIONS:
            v = (pos[0]+dx, pos[1]+dy)
            if v not in tiles or (v == LOCK and not has_key):
                continue
            state = (v, has_key or v == key)
            if state not in before:
                before[state] = current
                pending.append(state)
    return []
