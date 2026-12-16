"""Braid gameplay candidate. Preserve the native rounded milliseconds for every 60 Hz frame."""
TOTAL = 44851
SCALE = 1000


def stamp(i):
    if type(i) is not int or not 0 <= i < TOTAL:
        raise ValueError('Expected a native frame inside this source')
    return (50*i+1)//3


def ticks(count):
    if type(count) is not int or not 0 < count <= TOTAL:
        raise ValueError('Bad source frame count')
    return count


def expand(pts):
    ticks(len(pts))
    if any(type(p) is not int for p in pts):
        raise ValueError('Expected integer milliseconds')
    first = (pts[0]*3+25)//50
    exact = [stamp(first+i) for i in range(len(pts))]
    if exact != list(pts):
        raise ValueError('Discontinuous source or wrong millisecond phase')
    return exact


def validate(pts, frames):
    if list(frames) != expand(pts):
        raise ValueError('No repeats or missing frames allowed')
