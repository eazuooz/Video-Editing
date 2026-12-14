"""Integer cells for the 046 fox relief. Contrast is a code-value example, not perceived brightness."""
from fractions import Fraction


def stair(lengths):
    x = 0
    points = []
    for y, run in enumerate(lengths):
        if type(run) is not int or run < 1:
            raise ValueError("one or more tiles in every row")
        points.extend((col, y) for col in range(x, x + run))
        x += run
    return tuple(points)


def highlights(phase):
    """Dark spot moving right over a light patch, with conserved two-cell contrast."""
    if phase not in (0, 1, 2):
        raise ValueError("left, intermediate or right")
    return (46 + phase * 80, 206 - phase * 80)


def centre(pair):
    left, right = (206 - v for v in pair)
    if min(left, right) < 0 or left + right == 0:
        raise ValueError("spot must be visible against the patch")
    return Fraction(right, left + right)


def weave(light_quarters):
    """Repeat one 2×2 pattern across a four-by-four swatch."""
    if light_quarters not in range(5):
        raise ValueError("coverage must be zero to four quarters")
    rank = ((0, 2), (3, 1))
    return tuple("".join("+" if rank[y % 2][x % 2] < light_quarters else "-"
                         for x in range(4)) for y in range(4))


def geometry():
    diagonal = stair((2, 2, 2, 2, 2))
    elbow = (2, 0)
    return dict(diagonal=diagonal, doubled=diagonal + (elbow,), remove=elbow,
                uneven=stair((2, 2, 1, 3, 2)), bend=stair((4, 3, 2, 1)),
                eye=[dict(tiles=highlights(k), centre=str(centre(highlights(k)))) for k in range(3)],
                fur=[dict(pattern=weave(k), pale=4*k, dark=16-4*k) for k in range(5)])
