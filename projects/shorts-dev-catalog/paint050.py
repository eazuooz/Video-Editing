"""World-space paint swatches, camera projection and finite brush travel."""

from dataclasses import dataclass
from math import dist, floor, isfinite

# Origin at the eye. z points toward the wall, y up. All distances in metres.
HAND = (.20, -.40, 0.)
REACH = 1.20
WIDTH = .20
HEIGHT = .40
PIXELS = 1080


@dataclass(frozen=True)
class Shelf:
    front: float = .45
    top: float = -.12


def project(x, depth):
    """Horizontal displacement from the centre of our square 90-degree camera."""
    if not isfinite(depth) or depth <= 0:
        raise ValueError("The swatch must be in front of the viewer")
    return PIXELS * .5 * x / depth


def tile(point):
    """Half-open cells. Use integer millimetres to resolve exact seam positions."""
    x, y, _ = point
    return tuple(floor((round(pos * 1000) + size * .5) / size)
                 for pos, size in ((x, WIDTH * 1000), (y, HEIGHT * 1000)))


def meets_shelf(start, end, shelf):
    if not shelf or not start[2] < shelf.front < end[2]:
        return False
    fraction = (shelf.front - start[2]) / (end[2] - start[2])
    y = start[1] + fraction * (end[1] - start[1])
    return y <= shelf.top


def compare(depth, hand=HAND):
    """Two forward guidelines, without pretending the roller has reached the wall."""
    offset = project(hand[0], depth)
    return dict(eyeTile=tile((0., 0., depth)), parallelTile=tile((*hand[:2], depth)),
                shift=offset, gap=hand[0])


def paint(depth, shelf=None, hand=HAND, reach=REACH):
    """We preview only a visible patch. Paint it only when the handle can reach it."""
    project(0., depth)
    if not 0 <= hand[2] < depth or reach < 0:
        raise ValueError("Invalid starting depth or reach")
    spot = (0., 0., depth)
    visible = not meets_shelf((0., 0., 0.), spot, shelf)
    preview = tile(spot) if visible else None
    length = dist(hand, spot)
    if not visible:
        status = "hidden"
    elif meets_shelf(hand, spot, shelf):
        status = "shelf"
    elif length > reach:
        status = "too_far"
    else:
        status = "ready"
    return dict(preview=preview, painted=preview if status=="ready" else None,
                status=status, travel=length)
