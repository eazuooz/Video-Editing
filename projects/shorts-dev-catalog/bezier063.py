"""063. A courier's curved route. Distances and construction parameters are distinct."""
from bisect import bisect_left
from math import dist, isfinite
from itertools import accumulate, pairwise


def lerp(left, right, t):
    if not isfinite(t) or not 0 <= t <= 1:
        raise ValueError('fraction must be in [0,1]')
    return tuple((1.-t)*a+t*b for a,b in zip(left,right,strict=True))


def net(controls, t):
    """Return every row of the de Casteljau construction, including the final point."""
    row = tuple(tuple(p) for p in controls)
    if len(row)<2 or len(row[0]) not in (2,3):
        raise ValueError('need at least two points in 2D or 3D')
    if any(len(p)!=len(row[0]) or not all(map(isfinite,p)) for p in row):
        raise ValueError('bad coordinates')
    rows=[row]
    while len(row)>1:
        row=tuple(lerp(a,b,t) for a,b in pairwise(row))
        rows.append(row)
    return tuple(rows)


def point(controls,t):
    return net(controls,t)[-1][0]


def route(controls, count=384):
    if type(count)!=int or count<1:
        raise ValueError('positive integer count required')
    vertices=[point(controls,i/count) for i in range(count+1)]
    lengths=list(accumulate((dist(a,b) for a,b in pairwise(vertices)),initial=0.))
    return vertices,lengths


def at_distance(table, fraction):
    """Walk a polyline at a fraction of its measured length, not at parameter t."""
    if not 0<=fraction<=1:
        raise ValueError('outside route')
    vertices,lengths=table
    if fraction==0 or lengths[-1]==0:return vertices[0]
    if fraction==1:return vertices[-1]
    target=lengths[-1]*fraction
    k=bisect_left(lengths,target)
    return lerp(vertices[k-1],vertices[k],(target-lengths[k-1])/(lengths[k]-lengths[k-1]))


def clock(t):
    """Time control points are at thirds, so x(t) = t and y(t) eases both ends."""
    return point(((0,0),(1/3,0),(2/3,1),(1,1)),t)[1]
