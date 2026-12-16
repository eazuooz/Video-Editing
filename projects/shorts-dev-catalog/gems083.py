"""A four-handle experiment for a chest and a pouch, in Unity world units."""
from math import dist, isfinite
from random import Random

START = (-4., 1., 0.)
END = (4., 1., 0.)
ARCH = (START, (-4., 5., 0.), (4., 5., 0.), END)
DIRECT = (START, (-4/3, 1., 0.), (4/3, 1., 0.), END)


def between(a, b, t):
    if not 0 <= t <= 1:
        raise ValueError("Fraction must be in [0,1]")
    return tuple((1-t)*x + t*y for x, y in zip(a, b, strict=True))


def levels(t, points=ARCH):
    """Keep every construction point so the viewer can check the last one."""
    if len(points) != 4 or any(len(p) != 3 or not all(map(isfinite, p)) for p in points):
        raise ValueError("Expected four finite 3D points")
    rows = [tuple(points)]
    while len(rows[-1]) > 1:
        row = rows[-1]
        rows.append(tuple(between(a, b, t) for a, b in zip(row, row[1:])))
    return tuple(rows)


def position(t, points=ARCH):
    return levels(t, points)[-1][0]


def throw(seed):
    """Sample once per launch. All of its frames share the resulting pair."""
    rng = Random(seed)
    a = (rng.uniform(-4, -1), rng.uniform(2.1, 5.9), rng.uniform(-2.4, 2.4))
    b = (rng.uniform(1, 4), rng.uniform(2.1, 5.9), rng.uniform(-2.4, 2.4))
    return START, a, b, END


def arc(points=ARCH, steps=60):
    if type(steps) is not int or steps <= 0:
        raise ValueError("Use a positive number of steps")
    return tuple(position(j/steps, points) for j in range(steps+1))


def intervals(points=ARCH, steps=4):
    path = arc(points, steps)
    return [dist(a, b) for a, b in zip(path, path[1:])]
