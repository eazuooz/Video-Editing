"""Camera, brush and contact states in the 050 room. Distances are in metres."""
from math import dist
from paint050 import HAND, REACH, Shelf, paint, compare

GAME = {1, 7, 8, 27, 44}
ENDS = (6, 15, 22, 26, 32, 37, 41, 43)
SHELF = Shelf()


def view(i):
    if not 2 <= i <= 43 or i in GAME:
        raise ValueError(i)
    return next(j for j, end in enumerate(ENDS, 1) if i <= end)


def span(i):
    view(i)
    if i in (6, 14, 19, 22, 26, 29, 32, 36, 40):
        return 0, 0
    if i in (20, 37, 41):
        return 0, 96
    if i in (2, 12, 15, 25, 30, 31, 42, 43):
        return 0, 60
    return 0, 36


def smooth(x, start=0., end=1.):
    u = max(0., min(1., (x - start) / (end - start)))
    return u * u * (3. - 2. * u)


def pose(i, tick):
    duration = span(i)[1]
    if not 0 <= tick <= duration:
        raise ValueError((i, tick))
    t = tick / duration if duration else 1.
    v = view(i)
    u = smooth(t, .08, .89)
    # The wall moves in D3. In D7 the wall stays fixed and the observer walks.
    wall = 2. if 16 <= i <= 19 else 2. - u if i == 20 else 1.
    step = smooth(t, .05, .77) if i == 41 else 0.
    eye = step - 1. if v == 7 else 0.
    depth = wall - eye
    shelf = SHELF if v in (5, 6) else None
    lift = .30 * smooth(t, .06, .47) if i == 37 else 0.
    hand = (HAND[0], HAND[1] + lift, 0.)
    check = paint(depth, shelf, hand)
    comparison = compare(depth, hand)
    assert check['preview'] == (0, 0)
    tilt = smooth(t, .03, .64) if i in (25, 43) else float(26 <= i <= 41)
    tip = (hand[0] * (1. - tilt), hand[1] * (1. - tilt), depth)
    travel = dist(hand, tip)
    obstructed = check['status'] == 'shelf'
    # The deliberate error in D5 ignores the shelf. D6 stops at its front face.
    unsafe = 30 <= i <= 32
    limit = min(1., REACH / travel)
    if obstructed and not unsafe:
        limit = min(limit, SHELF.front / depth)
    extend = .22
    if i in (2, 15, 30, 42):
        extend += .78 * smooth(t, .06, .58)
    elif i == 3:
        extend = 1. - .78 * u
    elif i in (25, 43):
        extend += .78 * smooth(t, .50, .88)
    elif i in (26, 31, 32, 36, 39, 40, 41):
        extend = 1.
    elif i == 35:
        extend += .78 * u
    elif i == 37:
        extend = SHELF.front + (1. - SHELF.front) * smooth(t, .48, .84)
    elif i == 38:
        extend = .22 + .78 * u
    fraction = min(extend, limit)
    touched = fraction >= .999999
    # 0 blank, 1 selected square, 2 wrong neighbour. No midway snapping.
    stain = 0
    if touched:
        if i in (2, 3, 15, 42):
            stain = 2
        elif unsafe or check['painted'] is not None:
            stain = 1
    if stain == 1:
        assert tilt == 1. and (unsafe or check['status'] == 'ready')
    if stain == 2:
        assert tilt == 0. and comparison['parallelTile'] == (1, -1)
    # Ortho side at +X, top looking down, then front three-quarter.
    pov = v in (1, 3, 8) or i in (23, 24, 26, 28, 29, 30, 34)
    pitch, yaw = 12., -59.
    if i in (10, 11, 12):
        pitch, yaw = 0., -90.
    if i == 12:
        pitch, yaw = 90. * u, -90. * (1. - u)
    if i in (13, 14, 15):
        pitch, yaw = 90., 0.
    if i == 15:
        pitch, yaw = 90. - 76. * u, -53. * u
    if i == 31:
        yaw = -34. - 52. * u
    if i in (32, 35, 36, 37):
        pitch, yaw = 4., -85.
    if v == 7:
        pitch, yaw = 6., -72.
    s = dict(view=v, id=i, tick=tick, progress=u, pov=pov, pitch=pitch, yaw=yaw,
             wall=wall, hand=hand[1], eye=eye, step=step, tilt=tilt, fraction=fraction,
             stain=stain, unsafe=unsafe, blocked=obstructed, shelf=bool(shelf),
             preview=i not in (3, 4, 10, 11, 12, 33), travel=travel, shift=comparison['shift'],
             showBrush=i not in (4, 5, 6, 10, 11, 12, 16, 17, 18, 19, 20, 21, 22, 33, 34),
             showParallel=v == 3 or i in (2, 9, 13, 14, 15, 42),
             measure=i in (11, 12, 17, 18, 19, 20, 21, 22, 39, 40))
    return {k: round(a, 7) if type(a) is float else a for k, a in s.items()}


def testposes():
    for i in range(2, 44):
        if i in GAME:
            continue
        d = span(i)[1]
        ticks = {0, d // 2, d}
        if d >= 60:
            ticks.update((d // 4, 3 * d // 4))
        if i in (20, 37, 41):
            ticks.update(range(0, d + 1, 8))
        for tick in sorted(ticks):
            yield pose(i, tick)
