"""Original 30000/1001 Hz excerpts placed on the nearest 60 Hz boundary per cut."""
TOTAL = 18502
SCALE = 30000
STEP = 1001


def stamp(index):
    if type(index) is not int or not 0 <= index < TOTAL:
        raise ValueError('Frame outside the source')
    return index * STEP


def ticks(count):
    if type(count) is not int or not 0 < count <= TOTAL:
        raise ValueError('Bad source count')
    # A centre exactly at the exclusive end is outside the clip.
    return (count * STEP + 249) // 500


def expand(pts):
    size = ticks(len(pts))
    if any(type(p) is not int for p in pts):
        raise ValueError('Expected integer timestamps')
    start = pts[0] // STEP
    if list(pts) != [stamp(start+i) for i in range(len(pts))]:
        raise ValueError('Discontinuous source or wrong clock phase')
    # Match centres, including the source offset. Never interpolate pixels.
    return [pts[(500*i+250)//STEP] for i in range(size)]


def validate(pts, frames):
    if list(frames) != expand(pts):
        raise ValueError('Incorrect mapping to 60 Hz')
