"""A two-dimensional gradient-noise exercise for the four arrows and the hills.
The map's x axis runs right and its y axis down the diagram. No game data.
"""
from dataclasses import dataclass
from math import floor, hypot
from random import Random

# Keep the same six arrows when we move between the two highlighted cells.
DEMO = {(0, 0): (1, 0), (1, 0): (0, 1), (2, 0): (1, 0),
        (0, 1): (0, -1), (1, 1): (1, 0), (2, 1): (0, 1)}


def fade(t):
    if not 0 <= t <= 1:
        raise ValueError('Position must be within a cell')
    return t**3 * (10 + t * (6 * t - 15))


def blend(a, b, weight):
    return a * (1 - weight) + b * weight


def projection(arrow, delta):
    return arrow[0] * delta[0] + arrow[1] * delta[1]


@dataclass(frozen=True)
class Reading:
    dots: tuple
    rows: tuple
    weights: tuple
    value: float


def inside(field, cell, u, v):
    """The far edge can be inspected from either of the neighbouring cells."""
    wx, wy = fade(u), fade(v)
    x, y = cell
    dots = tuple(projection(field[x+i, y+j], (u-i, v-j))
                 for j in (0, 1) for i in (0, 1))
    near, far = blend(*dots[:2], wx), blend(*dots[2:], wx)
    return Reading(dots, (near, far), (wx, wy), blend(near, far, wy))


def height(field, x, y):
    i, j = floor(x), floor(y)
    return inside(field, (i, j), x-i, y-j).value


def arrows(size=6, seed=57):
    """Neighbouring cells look up the same vertex. Include a one-cell apron."""
    if size < 2:
        raise ValueError('Need two adjoining cells')
    rand = Random(seed)
    out = {}
    for j in range(-1, size+2):
        for i in range(-1, size+2):
            dx, dy = rand.choice([(1,0), (-1,0), (0,1), (0,-1),
                                  (1,1), (-1,1), (1,-1), (-1,-1)])
            scale = hypot(dx, dy)
            out[i, j] = (dx/scale, dy/scale)
    out.update(DEMO)
    return out


def surfaces(size=6, divisions=12, seed=57):
    """Sample adjacent vertices of two meshes with the same height range."""
    if divisions < 2:
        raise ValueError('Only sampling the corners would produce a flat grid')
    grid = arrows(size, seed)
    side = size * divisions + 1
    hills = [[height(grid, x/divisions, y/divisions) for x in range(side)] for y in range(side)]
    low, high = min(map(min, hills)), max(map(max, hills))
    rand = Random(seed)
    rough = [[rand.uniform(low, high) for x in range(side)] for y in range(side)]
    rough[0][0], rough[-1][-1] = low, high
    return rough, hills


def mean_step(vertices):
    across = [abs(a-b) for row in vertices for a,b in zip(row,row[1:])]
    down = [abs(a-b) for first,second in zip(vertices,vertices[1:])
            for a,b in zip(first,second,strict=True)]
    return sum(across+down) / (len(across)+len(down))


PROFILE_ROW = 17


def shore(row, level=0):
    """Sub-cell waterline crossings on a linear mesh section, ordered left to right."""
    if len(row)<2 or any(h==level for h in row):
        raise ValueError('Choose a non-degenerate section clear of the vertices')
    return [x+(level-a)/(b-a) for x,(a,b) in enumerate(zip(row,row[1:]))
            if (a-level)*(b-level)<0]


def readings():
    center = inside(DEMO, (0, 0), .5, .5)
    left = inside(DEMO, (0, 0), 1, .5)
    right = inside(DEMO, (1, 0), 0, .5)
    rough, hills = surfaces()
    return dict(sample=[.5,.5], dots=list(center.dots), rows=list(center.rows), result=center.value,
                seam=dict(plainSum=[sum(left.dots),sum(right.dots)], weighted=[left.value,right.value]),
                quarter=fade(.25), size=len(rough),
                sampleRow=PROFILE_ROW, crossings=[len(shore(a[PROFILE_ROW])) for a in (rough,hills)],
                meanNeighbourStep=[round(mean_step(v),6) for v in (rough,hills)],
                heightRange=[round(op(map(op,hills)),6) for op in (min,max)])
