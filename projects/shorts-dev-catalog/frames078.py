"""Project Zomboid Build 41, one 256-tick frame at 15360 Hz per 60 Hz delivery frame."""
STEP=256

def expand(pts):
    if not pts or pts[0]<0 or pts[0]%STEP or any(b-a!=STEP for a,b in zip(pts,pts[1:])):
        raise ValueError('Expected consecutive h_LXz6e1X2s source timestamps')
    return list(pts)

def validate(pts, output):
    if expand(pts)!=list(output):
        raise ValueError('Every source frame must occur once in order')
