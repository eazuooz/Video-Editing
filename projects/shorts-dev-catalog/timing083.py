"""Map the developer's 25 Hz gameplay onto 60 Hz without stretching the cut."""
from itertools import groupby

STEP = 512
TOTAL = 1754
SCALE = 12800


def ticks(source_frames):
    if type(source_frames) is not int or not 0 < source_frames <= TOTAL:
        raise ValueError("Source frame count outside the movie")
    # 60/25 = 12/5. The nearest boundary differs by at most 1/150 second.
    return (12*source_frames + 2)//5


def expand(pts):
    if not pts or any(type(p) is not int or p < 0 or p >= TOTAL*STEP or p % STEP for p in pts):
        raise ValueError("Expected timestamps on the 12800 Hz presentation clock")
    if any(b-a != STEP for a,b in zip(pts, pts[1:])):
        raise ValueError("A cut must use consecutive original frames")
    # Use the source visible at the centre of each output interval.
    return [pts[((2*j+1)*5)//24] for j in range(ticks(len(pts)))]


def validate(pts, output):
    if expand(pts) != list(output):
        raise ValueError("Only cadence repeats at 60 Hz are allowed")
    consumed = 0
    for n,(stamp,group) in enumerate(groupby(output), 1):
        size = sum(1 for _ in group)
        consumed += size
        if stamp != pts[n-1] or size not in (2,3) or consumed != ticks(n):
            raise ValueError("A frame was replayed, dropped or held")
    if consumed != ticks(len(pts)):
        raise ValueError("The entire shot must fit")
