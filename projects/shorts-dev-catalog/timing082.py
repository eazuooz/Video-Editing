"""Keep the 60 Hz game clock exactly once per source frame."""
STEP=256
TOTAL=56104


def expand(pts):
    if not pts or any(type(t) is not int or t<0 or t>=STEP*TOTAL or t%STEP for t in pts):
        raise ValueError("Expected a nonempty window on the original 15360 Hz clock")
    if any(b-a!=STEP for a,b in zip(pts,pts[1:])):
        raise ValueError("Missing, reversed or repeated game frame")
    return list(pts)


def validate(pts,output):
    if expand(pts)!=list(output):
        raise ValueError("Each source timestamp must appear once at 60 Hz")
