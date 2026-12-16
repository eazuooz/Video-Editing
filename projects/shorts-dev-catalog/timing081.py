"""Present each 30 fps frame of Lost twice at 60 Hz, without replaying a shot."""
STEP=512
TOTAL=6356


def expand(pts):
    if not pts or any(type(t) is not int or t<0 or t>=STEP*TOTAL or t%STEP for t in pts):
        raise ValueError("Expected a window on the original 15360 Hz clock")
    if any(b-a!=STEP for a,b in zip(pts,pts[1:])):
        raise ValueError("Missing, reversed or repeated game frame")
    return [t for t in pts for _ in range(2)]


def validate(pts,output):
    if expand(pts)!=list(output):
        raise ValueError("Each source timestamp must be presented twice at 60 Hz")
