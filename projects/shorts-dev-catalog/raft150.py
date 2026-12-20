"""Three linked floats on a dry test stand. SI units, no buoyancy or drag."""
from math import sin, cos, pi

CHAIN = ((0,1),(1,2))
TRIANGLE = (*CHAIN, (0,2))


def connected(edges, start):
    group = {start}
    for a,b in edges:
        if not (0 <= a < 3 and 0 <= b < 3 and a != b):
            raise ValueError("invalid link")
    for _ in range(2):
        for a,b in edges:
            if a in group or b in group:
                group.update((a,b))
    return group


def pose(seconds, edges=CHAIN, anchor=None, impulse=0., spin=0.):
    if not 0 <= seconds <= .5 or anchor not in (None, 0, 1, 2):
        raise ValueError("dry stand interval and anchor")
    result = []
    for n in range(3):
        body = connected(edges, n)
        locked = anchor in body
        t = 0 if locked else seconds
        drift = impulse * t / len(body) if 0 in body else 0.
        centre = sum(body)/len(body)
        angle = spin*t if 0 in body else 0.
        # Read the position of each centre, including its rotation about the group.
        result.append([round(centre+drift+(n-centre)*cos(angle),6),
                       round(2-4.905*t*t,6),round((n-centre)*sin(angle),6),round(angle,6)])
    return result


def report():
    return dict(stand=pose(0), free=pose(.5, (), impulse=3.), joined=pose(.5,impulse=3.),
                rotated=pose(.5, spin=pi), held=pose(.5, anchor=0),
                cut=pose(.5, CHAIN[:1], anchor=0), backup=pose(.5, ((0,1),(0,2)),anchor=0))
