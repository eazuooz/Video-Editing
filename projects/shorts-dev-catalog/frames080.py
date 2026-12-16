"""Planet Coaster 2. Match 60000/1001 game frames to 60 Hz without resetting inside a shot."""
from fractions import Fraction


def boundary(frame):
    return round(Fraction(frame * 1001, 1000))


def expand(pts):
    if not pts or any(type(t) is not int or t < 0 for t in pts):
        raise ValueError("A nonempty window of millisecond timestamps is required")
    if any(b-a not in (16,17) for a,b in zip(pts,pts[1:])):
        raise ValueError("A frame is skipped, out of order or repeated")
    first=round(Fraction(60*pts[0],1001))
    if first+len(pts)>6638:
        raise ValueError("Past the source end")
    out=[]
    for j,stamp in enumerate(pts):
        if not -51 <= 60*stamp - (first+j)*1001 <= 30:
            raise ValueError("Timestamp drift on the original clock")
        out.extend([stamp]*(boundary(j+1)-boundary(j)))
    return out


def validate(pts, output):
    if expand(pts)!=list(output):
        raise ValueError("Wrong duration, source order or display boundary")
