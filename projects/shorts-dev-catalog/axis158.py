"""A warehouse tank, four fixed posts and one front cap, in metres.

+X width, +Y up, +Z front. The side drawing is (Z, Y). Changing two
arguments rebuilds the box once. The other control is a rigid lift, turn
and set-down. This is a dimension experiment, with no load or fluid model.
"""
from math import cos, pi, sin

HZ, END = 60, 120
CASES = ('base', 'swap', 'turn')
WIDTH, HEIGHT, LENGTH = 3, 2, 6
DECK, PAD_HALF = 1, .25
CAP_DEPTH, CAP_RADIUS = .25, .4
POSTS = tuple((x, DECK, z) for x in (-1, 1) for z in (-.75, .75))


def _ease(t):
    return t*t*(3-2*t)


def _pose(case, tick):
    if case != 'turn':
        h, length = (LENGTH, HEIGHT) if case == 'swap' and tick >= HZ else (HEIGHT, LENGTH)
        return h, length, DECK+h/2, 0
    # Lift the centre clear of the posts before turning about the width
    # axis. The 5 m centre exceeds deck + half-diagonal throughout the turn.
    if tick <= 30:
        return HEIGHT, LENGTH, 2+3*_ease(tick/30), 0
    if tick < 90:
        return HEIGHT, LENGTH, 5, -90*_ease((tick-30)/60)
    return HEIGHT, LENGTH, 5-_ease((tick-90)/30), -90


def frame(case, tick):
    """One 60 Hz sample. For Unity, apply local size then rotation about X."""
    if case not in CASES or type(tick) != int or not 0 <= tick <= END:
        raise ValueError('Expected base, swap or turn and an integer tick from 0 to 120')
    h, length, cy, angle = _pose(case, tick)
    a = -angle*pi/180
    c, s = (0, 1) if angle == -90 else (cos(a), sin(a))

    def world(x, y, z):
        return [x, cy+c*y+s*z, c*z-s*y]

    # Preserve cyclic vertex order, starting at the local rear bottom.
    side = [world(0, y, z)[2:0:-1] for y, z in
            ((-h/2,-length/2), (-h/2,length/2), (h/2,length/2), (h/2,-length/2))]
    zs, ys = zip(*side)
    bottom, top = min(ys), max(ys)
    gap = bottom-DECK
    # During the turn the body is strictly clear of every post. On the two
    # level faces, test the complete square pad and the marked point separately.
    contacts, aligned, marks = [], [], []
    for x, y, z in POSTS:
        mark = world(x, -h/2, z)
        marks.append(mark)
        contacts.append(gap == 0 and abs(x)+PAD_HALF <= WIDTH/2
                        and min(zs) <= z-PAD_HALF and z+PAD_HALF <= max(zs))
        aligned.append(mark == [x, y, z])
    front = dict(axis=[0, s, c], base=world(0, 0, length/2),
                 tip=world(0, 0, length/2+CAP_DEPTH), radius=CAP_RADIUS)
    return dict(case=case, tick=tick, localSize=[WIDTH, h, length], angleX=angle,
                centre=[0, cy, 0], sideZY=side, boundsZY=[min(zs), bottom, max(zs), top],
                bodyVolume=WIDTH*h*length, cap=front, postTops=[list(p) for p in POSTS],
                marks=marks, padsTouch=contacts, marksMeet=aligned, clearance=gap)


def report():
    snapshots = {}
    for case in CASES:
        f = frame(case, END)
        snapshots[case] = dict(localSize=f['localSize'], angleX=f['angleX'],
                               boundsZY=f['boundsZY'], volume=f['bodyVolume'],
                               capAxis=f['cap']['axis'], capTip=f['cap']['tip'],
                               contacts=sum(f['padsTouch']), aligned=sum(f['marksMeet']))
    return dict(hz=HZ, ticks=[0, END], swapAt=HZ, turnStops=[0, 30, 90, END],
                dimensions='metres, X width, Y height, Z length, front +Z',
                side='Z right, Y up, body only', volume='outer box in cubic metres, cap excluded',
                postTops=[list(p) for p in POSTS], padSide=2*PAD_HALF,
                snapshots=snapshots, gameImplementation=False, engineMeasured=False)
