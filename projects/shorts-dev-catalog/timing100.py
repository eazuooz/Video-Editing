"""Map the publisher's millisecond timestamps to 60 Hz without inventing between-frame pixels."""
from bisect import bisect_right
from functools import lru_cache
from series import Q, sha, read

SCALE = 1000
TOTAL = 8550


@lru_cache(maxsize=1)
def observed():
    path = Q/'100/overview-14fc3ddd2628e8da/times.json'
    if sha(path) != 'd8930e78d3ff21ae42004b9095f4ede66f76e84bda1d538e4f20cd11f7a86fd1':
        raise ValueError('Source clock changed')
    pts = tuple(read(path)['original'])
    if len(pts) != TOTAL or pts[0] != 0 or any(b-a not in (33,34) for a,b in zip(pts,pts[1:])):
        raise ValueError('Unexpected input cadence')
    return pts


def stamp(index):
    if type(index) is not int or not 0 <= index < TOTAL:
        raise ValueError('Not a measured frame')
    return observed()[index]


def expand(pts):
    """Take the frame displayed at each output centre inside an unbroken excerpt."""
    pts = tuple(pts)
    if not pts or any(type(p) is not int for p in pts):
        raise ValueError('Expected integer presentation times')
    clock = observed()
    first = clock.index(pts[0])
    if pts != clock[first:first+len(pts)] or first+len(pts) >= TOTAL:
        raise ValueError('Missing frame or exclusive limit')
    end = clock[first+len(pts)]
    # Compare in 1/120000 s units with an exclusive end.
    limits = [120*(t-pts[0]) for t in pts]
    centres = range(1000,120*(end-pts[0]),2000)
    return [pts[bisect_right(limits,t)-1] for t in centres]


def ticks(count):
    if type(count) is not int or not 0 < count < TOTAL:
        raise ValueError('Bad source count')
    return 2*count


def validate(pts,frames):
    if list(frames)!=expand(pts) or list(frames)!=[v for p in pts for v in (p,p)]:
        raise ValueError('Unexpected hold, skip or speed change')
