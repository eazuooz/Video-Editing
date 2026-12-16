"""Use the measured time between encoded osu! frames. It differs from the container base rate."""
from fractions import Fraction

STEP=Fraction(236220,14064)

def boundary(frame):
    return round(STEP*frame*60/1000)

def expand(pts):
    if not pts or any(type(t) is not int or not 0<=t<=236220 for t in pts):
        raise ValueError("Expected millisecond timestamps from the game")
    first=round(pts[0]/STEP)
    if any(b-a not in (16,17) for a,b in zip(pts,pts[1:])):
        raise ValueError("A missing or repeated game timestamp")
    out=[]
    for j,t in enumerate(pts):
        if abs(t-STEP*(first+j))>=1:
            raise ValueError("Unexpected source timestamp")
        out.extend([t]*(boundary(j+1)-boundary(j)))
    return out

def validate(pts,output):
    if list(output)!=expand(pts):
        raise ValueError("Source frames differ from the measured clock")
