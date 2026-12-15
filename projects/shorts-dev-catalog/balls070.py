"""Planar discs for the floor-cleaner study, separate from any game engine."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import ceil, exp, floor, hypot, isfinite
import random


@dataclass(frozen=True)
class Disc:
    x: float
    z: float
    r: float

    def __post_init__(self):
        if not all(map(isfinite, (self.x, self.z, self.r))) or self.r <= 0:
            raise ValueError("finite positions and positive radius required")


def touch(a, b):
    return (a.x-b.x)**2 + (a.z-b.z)**2 <= (a.r+b.r)**2


def reference(discs):
    return {(i,j) for i,j in combinations(range(len(discs)),2) if touch(discs[i],discs[j])}


def address(d, width):
    if not isfinite(width) or width <= 0:
        raise ValueError("finite positive cell width required")
    return floor(d.x/width), floor(d.z/width)


def candidates(discs, width):
    """Inspect all earlier insertions within the possible contact radius."""
    cells=defaultdict(list)
    largest=max((d.r for d in discs), default=0)
    for j, d in enumerate(discs):
        x,z=address(d,width)
        reach=ceil((d.r+largest)/width)
        for u in range(x-reach,x+reach+1):
            for v in range(z-reach,z+reach+1):
                for i in cells.get((u,v),()):
                    yield i,j
        cells[x,z].append(j)


def nearby(discs, width):
    return {(i,j) for i,j in candidates(discs,width) if touch(discs[i],discs[j])}


def separate(a,b):
    """One isolated pair with equal movement priority, without bounce."""
    dx,dz=b.x-a.x,b.z-a.z
    distance=hypot(dx,dz)
    half=max(0,a.r+b.r-distance)*.5
    ux,uz=(dx/distance,dz/distance) if distance else (1.,0.)
    return Disc(a.x-ux*half,a.z-uz*half,a.r), Disc(b.x+ux*half,b.z+uz*half,b.r)


def displaced(dt, speed, drag):
    if not all(map(isfinite,(dt,speed,drag))) or dt<0 or drag<0:
        raise ValueError("invalid time or drag")
    v=speed*exp(-drag*dt)
    return ((speed-v)/drag if drag else speed*dt), v


def lit(dx,dz,reach,shape):
    """Point samples in local space. The cleaner faces positive X."""
    if reach<0:raise ValueError("negative range")
    if shape=='circle':
        return dx*dx+dz*dz<=reach*reach
    if shape=='fan':
        return abs(dz)<=dx and dx*dx+dz*dz<=reach*reach
    if shape=='strip':
        # Segment with rounded caps, half width 0.25.
        closest=min(reach,max(0,dx))
        return (dx-closest)**2+dz**2<=.25**2
    raise ValueError(shape)


def room(n=256,half_span=5,seed=70):
    rng=random.Random(seed)
    return [Disc(rng.uniform(-half_span,half_span),rng.uniform(-half_span,half_span),.25) for _ in range(n)]
