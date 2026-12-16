"""Follow the same arrows with independent carts; reserve a destination cell on each step."""
from math import atan2, degrees, pi
from field086 import Yard, GOAL, field


def convoy():
    return [(x,z) for x in range(1,6) for z in range(4,8)]


def turns():
    d, arrows, _ = field(Yard())
    at = dict(enumerate(convoy()))
    history = [at]
    while at:
        after = {}
        used = set()
        for i, p in sorted(at.items(), key=lambda row:(d[row[1]], row[0])):
            if p == GOAL:
                continue
            q = arrows[p]
            # Carts downstream have already reserved their end of this step.
            dest = p if q in used else q
            assert dest not in used
            after[i] = dest
            used.add(dest)
        assert sum(d[p]+1 for p in after.values()) < sum(d[p]+1 for p in at.values())
        history.append(after)
        at = after
    return history


def counts(history):
    moves = holds = 0
    for before, after in zip(history, history[1:]):
        for i, q in after.items():
            if before[i] == q:
                holds += 1
            else:
                moves += 1
    return moves, holds


def facing(p, q):
    if abs(q[0]-p[0]) + abs(q[1]-p[1]) != 1:
        raise ValueError("Only cardinal neighbours")
    return degrees(atan2(q[0]-p[0], q[1]-p[1]))


def ease(x):
    x = min(1., max(0.,x))
    return x*x*(3.-2.*x)


def step(p, q, last, fraction, distance, radius):
    if not 0 <= fraction <= 1 or radius <= 0:
        raise ValueError("Invalid wheel movement")
    yaw = last if p == q else facing(p,q)
    delta = (yaw-last+180) % 360-180
    u = ease((fraction-.22)/.78)
    x, z = [a+(b-a)*u for a,b in zip(p,q)]
    travelled = distance + (u if p != q else 0.)
    return x, z, last+delta*ease(fraction/.22), (travelled/radius*180/pi)%360
