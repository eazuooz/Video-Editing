"""Expand each original road frame twice. The MP4 times use a millisecond clock."""
from series import read,sha,Q
from functools import lru_cache

TOTAL=9008


@lru_cache(maxsize=1)
def times():
    src=Q/'095/overview-155f3b4f4d67ad2d/times.json'
    if sha(src)!='f71c81fa2dc0c68bc9e25ae011e49ab0df345a710a172fc04e0cd549ef6dcdf4':
        raise ValueError("Changed presentation clock")
    pts=tuple(read(src)['original'])
    if len(pts)!=TOTAL or any(type(t) is not int or abs(i*100-3*t)>2 for i,t in enumerate(pts)):
        raise ValueError("Irregular frame times")
    if any(b-a not in (33,34) for a,b in zip(pts,pts[1:])):
        raise ValueError("Gap in road clip")
    return pts


def expand(pts):
    if not pts or any(type(t) is not int for t in pts):
        raise ValueError("Expected original timestamps in milliseconds")
    start=times().index(pts[0])
    if times()[start:start+len(pts)]!=tuple(pts):
        raise ValueError("Missing, reversed or repeated game frame")
    return [t for t in pts for _ in range(2)]


def validate(pts,output):
    if expand(pts)!=list(output):
        raise ValueError("Each source timestamp must be presented twice at 60 Hz")


SCALE = 1000


def ticks(count):
    if type(count) is not int or not 0 < count <= TOTAL:
        raise ValueError("Invalid input length")
    return count * 2


def stamp(index):
    if type(index) is not int or not 0 <= index < TOTAL:
        raise ValueError("Frame outside the clip")
    return times()[index]
