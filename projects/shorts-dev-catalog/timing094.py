"""Present each 30 fps frame of the kitchen sequence twice at 60 Hz, without replaying a shot."""
STEP=512
TOTAL=1214


def expand(pts):
    if not pts or any(type(t) is not int or t<0 or t>=STEP*TOTAL or t%STEP for t in pts):
        raise ValueError("Expected a window on the original 15360 Hz clock")
    if any(b-a!=STEP for a,b in zip(pts,pts[1:])):
        raise ValueError("Missing, reversed or repeated game frame")
    return [t for t in pts for _ in range(2)]


def validate(pts,output):
    if expand(pts)!=list(output):
        raise ValueError("Each source timestamp must be presented twice at 60 Hz")


SCALE = 15360


def ticks(count):
    if type(count) is not int or not 0 < count <= TOTAL:
        raise ValueError("Invalid input length")
    return count * 2


def stamp(index):
    if type(index) is not int or not 0 <= index < TOTAL:
        raise ValueError("Frame outside the clip")
    return index * STEP
