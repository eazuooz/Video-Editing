"""Dig a maze one passage at a time, keeping paths and pending decisions separate."""
from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Move:
    action: str
    trail: tuple
    visited: tuple
    passages: tuple
    options: tuple


def adjacent(cell, width, height):
    y, x = divmod(cell, width)
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        if 0 <= x+dx < width and 0 <= y+dy < height:
            yield (y+dy)*width+x+dx


def dig(width, height, start=0, *, seed=0, picks=()):
    """Choose among unseen neighbors. Picks specifies a replayable prefix for a lesson."""
    if any(type(k) is not int for k in (width, height, start)) or min(width, height) < 1:
        raise ValueError("positive rectangular grid required")
    if not 0 <= start < width*height:
        raise ValueError("start outside the maze")
    rng = Random(seed)
    todo = list(reversed(picks))
    trail = [start]
    visited = [start]
    carved = []
    action = "start"
    while trail:
        at = trail[-1]
        options = tuple(c for c in adjacent(at, width, height) if c not in visited)
        yield Move(action, tuple(trail), tuple(visited), tuple(carved), options)
        if options:
            dest = todo.pop() if todo else rng.choice(options)
            if type(dest) is not int or dest not in options:
                raise ValueError("cannot dig there")
            carved.append((at, dest))
            visited.append(dest)
            trail.append(dest)
            action = "dig"
        else:
            trail.pop()
            action = "back"
    if todo:
        raise ValueError("extra choices")
    yield Move("done", (), tuple(visited), tuple(carved), ())


def pixel(j, width=3):
    y, x = divmod(j, width)
    return 2*x+1, 2*y+1


def hallway(a, b, width=3):
    x1, y1 = pixel(a, width)
    x2, y2 = pixel(b, width)
    if abs(x2-x1)+abs(y2-y1) != 2:
        raise ValueError("not adjacent")
    return (x1+x2)//2, (y1+y2)//2


# Visit labels 1..9, counted along the path. The first six stops leave the east side untouched.
FIRST = (1,4,7,6,3,8,5,2)
SECOND = (1,2,5,8,7,4,3,6)
STORY = tuple(dig(3,3,picks=FIRST))
OTHER = tuple(dig(3,3,picks=SECOND))
