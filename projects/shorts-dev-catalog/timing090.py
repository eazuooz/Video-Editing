"""Integer 60 Hz source clock for the field shots."""
TOTAL=37634
SCALE=15360
STEP=256


def stamp(index):
    if type(index)!=int or not 0<=index<TOTAL:
        raise ValueError('Source index out of range')
    return STEP*index


def ticks(count):
    if type(count)!=int or not 0<count<=TOTAL:
        raise ValueError('Invalid duration')
    return count


def expand(pts):
    ticks(len(pts))
    if any(type(t)!=int for t in pts):raise ValueError('Expected native PTS')
    first=pts[0]//STEP
    if list(pts)!=[stamp(first+i)for i in range(len(pts))]:
        raise ValueError('Unexpected source interval')
    return list(pts)


def validate(pts,frames):
    if expand(pts)!=list(frames):
        raise ValueError('One original picture per output frame')
