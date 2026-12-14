"""049. Toy room coordinates in metres. No connection to a particular game engine."""
from math import atan2, degrees, hypot, isclose

# A near red marker and a farther blue marker seen through a gap between wall sections.
RED = (0, 3)
BLUE = (-3, 6)
MARKERS = (RED, BLUE, (5, 2), (-4, 2), (1, -2), (-2, 11), (0, 10), (2, 9))
POST = (-.65, .65, 2)  # thin panel spanning left..right at depth z


def wall_hit(eye, goal, walls):
    """Return the nearest wall on the open segment, or the goal itself."""
    x0, z0 = eye
    x, z = goal
    if z == z0:
        raise ValueError("Use a ray crossing the depth axis")
    first = 1.
    for left, right, depth in walls:
        t = (depth-z0)/(z-z0)
        if 0 < t < first and left <= x0+t*(x-x0) <= right:
            first = t
    if first == 1:
        return goal
    return x0+first*(x-x0), z0+first*(z-z0)


def observe(eye, markers=MARKERS, walls=(POST,)):
    """Front is +z. The view spans 90 degrees; test single points only."""
    x0, z0 = eye
    close = [p for p in markers if hypot(p[0]-x0, p[1]-z0) <= 9]
    front = [p for p in close if p[1] > z0 and abs(p[0]-x0) <= p[1]-z0]
    ends = [wall_hit(eye, p, walls) for p in front]
    return close, front, ends, [p for p, end in zip(front, ends) if end == p]


def fill(previous, visible):
    """60 consecutive visible ticks to light one marker in our experiment."""
    return min(60, previous + 1) if visible else 0


def columns(n=17, walls=((-5,5,4),)):
    """For each screen x, return hit, wall height using depth, and using path length."""
    assert n >= 3 and n % 2 == 1
    for j in range(n):
        slope = 2*j/(n-1)-1
        goal = (slope*12, 12)
        x, z = wall_hit((0,0), goal, walls)
        if (x,z) == goal:
            yield None
        else:
            yield (x,z), 2/z, 2/hypot(x,z)


def ceiling(probes, span=.6):
    """Three upward samples. Only estimate tilt on one locally straight section."""
    (left, y0), (middle, y1), (right, y2) = probes
    if span <= 0:
        raise ValueError("Need distinct probe positions")
    if middle is None or not left == middle == right:
        return None
    if not isclose(y1-y0, y2-y1, abs_tol=1e-6):
        return None
    return degrees(atan2(y2-y0, span*2))
