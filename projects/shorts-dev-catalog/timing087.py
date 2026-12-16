"""One selected frame per 60 Hz tick from a 15360 Hz source."""
TOTAL = 54906
SCALE = 15360

def stamp(index):
    if type(index) is not int or not 0<=index<TOTAL:
        raise ValueError('Frame outside the source')
    return index * (SCALE // 60)


def ticks(count):
    if type(count) is not int or not 0 < count <= TOTAL:
        raise ValueError('Bad source frame count')
    return count


def expand(pts):
    ticks(len(pts))
    if any(type(p) is not int for p in pts):
        raise ValueError('Expected integer timestamps')
    first = pts[0]//256
    exact = [stamp(first+i) for i in range(len(pts))]
    if exact != list(pts):
        raise ValueError('Discontinuous source or wrong clock phase')
    return exact


def validate(pts, frames):
    if list(frames) != expand(pts):
        raise ValueError('No repeats or missing frames allowed')
