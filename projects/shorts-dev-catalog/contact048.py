"""Model-space experiments for 048. Distances are metres, y is up."""
from math import dist, hypot, sqrt
from typing import NamedTuple

EPS = 1e-8

def shift(a, vector, factor=1):
    return tuple(x + factor*y for x, y in zip(a, vector, strict=True))

def offset(a, b):
    return shift(a, b, -1)

def unit(v):
    length = hypot(*v)
    if length <= EPS:
        raise ValueError("The direction is undefined")
    return tuple(x/length for x in v)

class Reach(NamedTuple):
    knee: tuple
    ankle: tuple
    miss: float
    radius: float

def leg(hip, target, forward, thigh=.45, shin=.45):
    """The pole is a direction. A displaced ankle leaves a visible residual."""
    if min(thigh, shin) <= 0:
        raise ValueError("Invalid leg lengths")
    axis = unit(offset(target, hip))
    length = min(thigh+shin, max(abs(thigh-shin), dist(hip, target)))
    foot = shift(hip, axis, length)
    along = (length**2 + thigh**2 - shin**2)/(2*length)
    centre = shift(hip, axis, along)
    radius = sqrt(max(0, thigh**2-along**2))
    knee = centre
    if radius > EPS:
        dot = sum(x*y for x,y in zip(forward, axis, strict=True))
        bend = unit(shift(forward, axis, -dot))
        knee = shift(centre, bend, radius)
    return Reach(knee, foot, dist(foot, target), radius)

def supported_height(hips, targets, reach=.90):
    """Lowest necessary descent with pelvis level. Both targets are planted ankles."""
    if len(hips)!=2 or len(targets)!=2 or hips[0][1]!=hips[1][1]:
        raise ValueError("Need both hips at a common height")
    highest = hips[0][1]
    for (x,_,z),(a,y,b) in zip(hips,targets):
        gap = reach**2 - (x-a)**2 - (z-b)**2
        if gap < 0:
            raise ValueError("Shorten the stride first")
        highest = min(highest, y+sqrt(gap))
    if highest <= max(t[1] for t in targets):
        raise ValueError("Change the footholds first")
    return highest

def chain(points, goal, tolerance=.001, limit=12):
    """Keep every half pass for the reach-to-rail shot, including unsuccessful cases."""
    pose = list(points)
    base = pose[0]
    spans = [dist(a,b) for a,b in zip(pose,pose[1:])]
    if not spans or min(spans)<=EPS or limit<1 or tolerance<=0:
        raise ValueError("Invalid chain or iteration settings")
    yield 'start',tuple(pose)
    if dist(base, goal) >= sum(spans):
        ray = unit(offset(goal,base))
        for i,length in enumerate(spans):
            pose[i+1]=shift(pose[i],ray,length)
        yield 'extended',tuple(pose)
        return
    for _ in range(limit):
        if dist(pose[-1], goal)<=tolerance:
            return
        pose[-1]=goal
        for i in reversed(range(len(spans))):
            ray=unit(offset(pose[i],pose[i+1]))
            pose[i]=shift(pose[i+1],ray,spans[i])
        yield 'tip fixed',tuple(pose)
        pose[0]=base
        for i,length in enumerate(spans):
            ray=unit(offset(pose[i+1],pose[i]))
            pose[i+1]=shift(pose[i],ray,length)
        yield 'base fixed',tuple(pose)
