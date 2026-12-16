"""Two consecutive 60 Hz frames per exact 30 Hz image, no interpolation."""
TOTAL = 28448
SCALE = 15360
STEP = 512


def stamp(index):
    if type(index) is not int or not 0 <= index < TOTAL:
        raise ValueError('Frame outside the source')
    return index * STEP


def ticks(count):
    if type(count) is not int or not 0 < count <= TOTAL:
        raise ValueError('Bad source count')
    return 2 * count


def expand(pts):
    size = ticks(len(pts))
    if any(type(p) is not int for p in pts):
        raise ValueError('Expected integer timestamps')
    start = pts[0] // STEP
    if list(pts) != [stamp(start+i) for i in range(len(pts))]:
        raise ValueError('Discontinuous source or wrong clock phase')
    return [pts[i//2] for i in range(size)]


def validate(pts, frames):
    if list(frames) != expand(pts):
        raise ValueError('Incorrect mapping to 60 Hz')
