"""Side view in metres, x toward the ladder and y up. This is an explanatory model."""
from dataclasses import dataclass
from math import dist, isfinite, sqrt

@dataclass(frozen=True)
class Pose:
    root: tuple
    hinge: tuple
    end: tuple
    goal: tuple
    miss: float


def two_bones(root, goal, first, second, bend):
    if first <= 0 or second <= 0 or bend not in (-1, 1):
        raise ValueError("lengths must be positive and bend must select a side")
    if not all(isfinite(x) for x in (*root, *goal, first, second)):
        raise ValueError("nonfinite pose")
    x, y = root
    distance = dist(root, goal)
    dx, dy = (1., 0.) if distance == 0 else ((goal[0]-x)/distance, (goal[1]-y)/distance)
    reach = min(first+second, max(abs(first-second), distance))
    along = (first**2 - second**2 + reach**2)/(2*reach) if reach else 0.
    across = bend * sqrt(max(0., first**2-along**2))
    hinge = (x+along*dx-across*dy, y+along*dy+across*dx)
    end = (x+reach*dx, y+reach*dy)
    return Pose(root, hinge, end, goal, dist(end, goal))


def smooth(u):
    return u*u*(3-2*u)


def hand(u, spacing=.34, scale=1., strategy='blend', reach_up=0.):
    """Release, move two rungs and grip. The next rung is fixed before the reach."""
    if not (0 <= u <= 1 and spacing > 0 and scale > 0 and strategy in ('none','snap','blend')):
        raise ValueError('invalid climb')
    rise = smooth(u)
    base = 1.10
    grip = base+2*spacing
    shoulder = (-.35*scale, base+(.29*scale+reach_up)*rise)
    wrist_x = -.11*scale*(16*u*u*(1-u)*(1-u))
    recorded = base + .60*scale*rise
    offset = grip - (base+.60*scale)
    weight = {'none':0., 'snap':float(u==1), 'blend':rise}[strategy]
    return two_bones(shoulder,(wrist_x,recorded+weight*offset),.32*scale,.30*scale,-1)


def foot(u, spacing=.34, scale=1.):
    """The knee bends towards the rungs, unlike the elbow."""
    if not (0 <= u <= 1 and spacing > 0 and scale > 0):
        raise ValueError('invalid step')
    rise = smooth(u)
    hip = (-.52*scale, .12 + .58*scale + .32*scale*rise)
    goal = (-.10*scale*(16*u*u*(1-u)*(1-u)), .12+2*spacing*rise)
    return two_bones(hip,goal,.43*scale,.41*scale,1)
