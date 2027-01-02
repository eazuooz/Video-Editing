"""Lesson 4.3: a landscape is shaped (heights) and painted (weights). Everything on it is computed in ground.py.

The brush: `ring(t, h, at, size, share)` writes the two circles of the editor's brush into the states of the frame, so that the
lesson can draw them on the ground (values['Brush'] = dict(outer=points, inner=points, at=, size=, share=)).
"""
import math

import numpy as np

import ground as g
from film import mix, smooth
from surfaces import graph, shape, solid
from takes_1_2 import linear, path
from takes_2_1 import BALL, TUBE, bare
from takes_2_2 import SKYLIGHT, SUNLIGHT

HOME, AIM = (4300., 700., 1500.), (-250., 60., 150.)           # the usual view: up the valley from its lower end
SIZE = 60.                                                       # radius of the ball
ONES, NONE = np.ones((g.POINTS, g.POINTS)), np.zeros((g.POINTS, g.POINTS))


SUN = (-30., -68.)          # from the left and a little from behind the hills, so that their shape shows


def site(t, eye=HOME, look=AIM, fov=50., stuff='Meadow', h=None, painted=None, sun=None, blend='advanced', floor=False):
    """A new level with the landscape of this lesson. painted: weight of Dirt, only for the layered materials."""
    solid(t)
    bare(t, eye, look, fov=fov)
    sun = sun or SUN
    t.do(f'rot DirectionalLight {sun[0]} {sun[1]} 0')
    if not floor:
        t.do('hide Floor 1')
    g.new(t)
    if stuff == 'Meadow':
        g.meadow(t)
    elif stuff:
        g.layered(t, stuff, full=stuff == 'Rich', snow=stuff == 'Snowy')
    if stuff:
        g.cover(t, stuff)
    if painted is not None:
        g.layers(t, blend, which=('Grass', 'Dirt', 'Snow') if stuff == 'Snowy' else ('Grass', 'Dirt'))
        paint(t, painted, keep=blend == 'none')
    if h is not None:
        g.heights(t, h)
    return t.settle(40)


def paint(t, dirt, snow=None, keep=False):
    """The blend method Advanced Weight Blending: what one layer gains, the others lose. keep: No Weight Blending."""
    rest = 1 - (snow if snow is not None else 0)
    g.weight(t, 'Dirt', dirt * rest)
    if snow is not None:
        g.weight(t, 'Snow', snow)
    return g.weight(t, 'Grass', ONES if keep else (1 - dirt) * rest)


def ring(t, h, at, size, share=.5, on=True):
    turn = np.linspace(0, math.tau, 41)
    circle = lambda r: [[round(at[0] + r * math.cos(a)), round(at[1] + r * math.sin(a)), round(g.height_at(h, at[0] + r * math.cos(a), at[1] + r * math.sin(a)) + 6)] for a in turn]
    t.values['Brush'] = dict(on=on, at=[round(at[0]), round(at[1])], size=size, share=share, outer=circle(size), inner=circle(size * (1 - share)) if 0 < share < 1 else [])


# --- the ball ------------------------------------------------------------------------------------------------------------------

def _times(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def _angles(q):
    """FQuat::Rotator()"""
    x, y, z, w = q
    test, yaw = z * x - w * y, math.degrees(math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))
    if abs(test) > .4999995:
        side = math.copysign(1, test)
        return 90. * side, yaw, (side * yaw - math.degrees(2 * math.atan2(x, w)) + 180) % 360 - 180
    return math.degrees(math.asin(2 * test)), yaw, math.degrees(math.atan2(-2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))


def turned(way):
    """The rotation of a ball that rolls along (x, y, z, distance) without sliding."""
    q, out = (0., 0., 0., 1.), []
    for i, p in enumerate(way):
        if i:
            dx, dy = p[0] - way[i - 1][0], p[1] - way[i - 1][1]
            far, flat = p[3] - way[i - 1][3], math.hypot(dx, dy)
            if flat > 1e-6:
                a = far / SIZE / 2
                q = _times((-dy / flat * math.sin(a), dx / flat * math.sin(a), 0., math.cos(a)), q)
                n = math.sqrt(sum(v * v for v in q))
                q = tuple(v / n for v in q)
        out.append(_angles(q))
    return out


def ball(t, at):
    """A yellow ball with dark bands, so that one can see it roll."""
    shape(t, 'Ball', BALL, at, scale=(SIZE / 50,) * 3, Color=(1., .52, .02), Metallic=0., Roughness=.45)
    shape(t, 'Band', TUBE, at, scale=(SIZE / 50 * 1.012, SIZE / 50 * 1.012, .16), Color=(.03, .03, .035), Metallic=0., Roughness=.6)
    shape(t, 'Belt', TUBE, at, rot=(0, 0, 90), scale=(SIZE / 50 * 1.012, SIZE / 50 * 1.012, .16), Color=(.03, .03, .035), Metallic=0., Roughness=.6)
    return t.do('attach Band Ball', 'attach Belt Ball')


def rolling(t, way, seconds, cam=None):
    turns = turned(way)
    for i in range(round(seconds * 60)):
        k = min(i, len(way) - 1)
        t.put('Ball', way[k][:3], turns[k])
        if cam:
            cam(i / (seconds * 60 - 1))
        t.frame()
    return t


def rest(h, at=g.START):
    return (*at, g.height_at(h, *at) + SIZE)


# --- takes ----------------------------------------------------------------------------------------------------------------------

def rolls(stuff, painted=None, seconds=14.):
    """1, 30, 49: the ball is let go at the upper end of the valley."""
    def take(t):
        h = g.hills()
        site(t, stuff=stuff, h=h, painted=painted)
        ball(t, rest(h))
        t.settle(20)
        rolling(t, g.BALL, seconds)
    return take


def stays(t):          # 1, 49: the same way on flat ground
    site(t, stuff='Layered', painted=g.road())
    ball(t, rest(g.flat()))
    t.settle(20).hold(6.)


def net(t):            # 5: the ground, then the net that it is made of (180-)
    site(t, eye=(3600., 2300., 2300.), look=(-100., 0., 60.), h=g.hills())
    a, b = (3600., 2300., 2300.), (3300., 2600., 2250.)
    path(t, a, mix(a, b, .5), 3., (-100., 0., 60.), ease=linear)
    t.do('view wireframe').settle(6)
    t.gain = 2.2
    path(t, mix(a, b, .5), b, 5., (-100., 0., 60.), ease=linear)


def fight(t):          # 6, 7: the Basic level (0-119), the new ground covers its floor (120-239), a pit shows the floor again (240-419), without the floor (420-539)
    solid(t)
    eye, aim = (-950., -560., 560.), (0., 0., -40.)
    bare(t, eye, aim, fov=50.)
    t.do(f'rot DirectionalLight {SUN[0]} {SUN[1]} 0').settle(20).hold(2.)
    g.new(t)
    g.cover(g.meadow(t), 'Meadow').settle(40).hold(2.)
    pit = lambda q: NONE - g.dab((0., 0.), 420., .7) * 170. * q
    for i in range(180):
        if i % 2 == 0:
            g.heights(t, pit(smooth(min(1., i / 130))))
        t.frame()
    t.do('hide Floor 1').settle(4).hold(2.)


def fresh(t):          # 13-17: the flat meadow
    site(t, eye=(3600., 2300., 2300.), look=(-100., 0., 60.))
    path(t, (3600., 2300., 2300.), (3300., 2600., 2250.), 6., (-100., 0., 60.), ease=linear)


NEAR, NEAR_AIM = (1500., 1000., 900.), (0., 0., 60.)


def pushing(t, h, way, size, share, high, seconds, sign=1):
    """The brush is drawn along `way`; every point of the ground rises as long as the brush is over it."""
    n = round(seconds * 60)
    spots = [way(i / (n - 1)) for i in range(n)]
    total = sum(g.dab(p, size, share) for p in spots).max()
    for i, p in enumerate(spots):
        h = h + sign * high / total * g.dab(p, size, share)
        if i % 2 == 0:
            g.heights(t, h)
        ring(t, h, p, size, share)
        t.frame()
    return h


def ready(t, *steps):
    """A part of the ground needs its own shader when a new layer reaches it, and shows a gray checkerboard until that is loaded.
    So every step of the painting is shown to the engine before the film starts; the last one is the state the film begins with."""
    for step in steps:
        step()
        t.settle(60)
    return t


def raising(t):        # 18, 19: a ridge rises under the brush (0-299), with Shift the ground sinks (300-599)
    site(t, NEAR, NEAR_AIM, 55., sun=(-42., -68.))
    h = pushing(t, g.flat(), lambda q: (-150. + 300 * math.sin(q * math.tau * .75), -750. + 1100 * smooth(q)), 500., .5, 330., 5.)
    pushing(t, h, lambda q: (520. + 120 * math.cos(q * math.tau * 1.5), 60. + 170 * math.sin(q * math.tau * 1.5)), 620., .5, 190., 5., -1)


def whole(t):          # 20: the brush of 2048 lifts nearly all of the ground
    site(t, eye=(4300., 1500., 1900.), look=(0., 0., 100.))
    pushing(t, g.flat(), lambda q: (120 * math.sin(q * 6), 120 * math.cos(q * 6)), 2048., .5, 620., 5.)
    t.hold(1.)


def sizes(t):          # 21: 500 (0-149), 1000 (150-299); then the same brush with half and with full strength at the same time (300-539)
    site(t, eye=(2500., 0., 1150.), look=(0., 0., 60.), fov=55.)
    h = pushing(t, g.flat(), lambda q: (0., 1000.), 500., .5, 300., 2.5)
    pushing(t, h, lambda q: (0., -700.), 1000., .5, 300., 2.5)
    for i in range(240):
        q = min(1., i / 200)
        if i % 2 == 0:
            g.heights(t, g.bumps(((0., 900.), 700., .5, 200. * q), ((0., -900.), 700., .5, 400. * q)))
        t.values.pop('Brush', None)
        t.frame()


def falloffs(t):       # 22, 23: falloff 0, 0.5, 1 rise together (0-149), then the camera goes down to the side (150-329) and stays
    spots = ((0., 1600.), (0., 0.), (0., -1600.))
    side, high = ((3300., 0., 330.), (0., 0., 130.)), ((2700., 0., 1700.), (0., 0., 40.))
    site(t, *high, 60.)
    for i in range(150):
        if i % 2 == 0:
            g.heights(t, g.bumps(*((at, 700., share, 400. * smooth(i / 148)) for at, share in zip(spots, (0., .5, 1.)))))
        t.frame()
    path(t, high[0], side[0], 3., high[1], side[1])
    t.hold(4.)


def two_hills(t):      # 24, 26: the left hill, the right hill, the slope at the upper end
    site(t)
    h = g.flat()
    for at, size, share, high in g.LEFT + g.RIGHT:
        for i in range(48):
            if i % 2 == 0:
                g.heights(t, h + g.dab(at, size, share) * high * smooth(i / 46))
            ring(t, h + g.dab(at, size, share) * high * smooth(i / 46), at, size, share)
            t.frame()
        h = h + g.dab(at, size, share) * high
    for i in range(90):
        now = h + g.slope() * smooth(i / 88)
        if i % 2 == 0:
            g.heights(t, now)
        t.values.pop('Brush', None)
        t.frame()
    t.hold(2.)


def rough(seed=4, high=1.):
    """Bumps with a width of some metres."""
    coarse = np.random.default_rng(seed).uniform(-1, 1, (20, 20))
    i = np.linspace(0, 19 - 1e-6, g.POINTS)
    a, f = i.astype(int), i % 1
    f = f * f * (3 - 2 * f)
    row = coarse[:, a] * (1 - f) + coarse[:, np.minimum(a + 1, 19)] * f
    return high * (row[a] * (1 - f[:, None]) + row[np.minimum(a + 1, 19)] * f[:, None])


def softer(h):
    p = np.pad(h, 1, 'edge')
    return (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * p[1:-1, 1:-1]) / 8


def smoothing(t):      # 25, 26: a bumpy hill gets round (0-299); rubbed on, even its top sinks (300-599)
    site(t, NEAR, (0., 0., 130.), 55.)
    h = g.bumps(((0., 0.), 1000., .8, 330.)) + rough(high=75.) * g.dab((0., 0.), 1300., .5)
    g.heights(t, h)
    t.settle(20)
    for i in range(600):
        at = (420 * math.cos(i / 24), 420 * math.sin(i / 24)) if i < 300 else (160 * math.cos(i / 20), 160 * math.sin(i / 20))
        size = 650.
        if i % 2 == 0:
            for _ in range(1 if i < 300 else 5):
                h = h + (softer(h) - h) * g.dab(at, size, .5)
            g.heights(t, h)
        ring(t, h, at, size)
        t.values['Top'] = round(float(h.max()))
        t.frame()


def flattening(t):     # 27: pressed first high on the slope (0-239), pressed first low (240-479); the ground is the same
    site(t, (2300., 1300., 1150.), (0., 0., 130.), 50.)
    start = g.bumps(((-250., -250.), 1300., .9, 420.)) + rough(9, 40.)
    for first in ((-60., -60.), (620., 560.)):
        h, level = start, g.height_at(start, *first)
        g.heights(t, h)
        t.settle(16)
        t.values['Level'] = round(level)
        for i in range(240):
            q = smooth(min(1., max(0., (i - 40) / 180)))
            at = (first[0] + 330 * math.sin(q * math.tau), first[1] + 330 * (1 - math.cos(q * math.tau)) / 1.4 - 0.)
            if i >= 40 and i % 2 == 0:
                h = h + (level - h) * .16 * g.dab(at, 520., .5)
                g.heights(t, h)
            ring(t, h, at if i >= 40 else first, 520.)
            t.frame()


def others(t):         # 28: Ramp (0-179), Erosion (180-359), Noise (360-539)
    site(t, (2300., 1300., 1150.), (0., 0., 130.), 50.)
    step = 330. * np.clip((400. - g.XS) / 160., 0, 1)
    a, b = np.array((-600., 0.)), np.array((1200., 0.))
    q = np.clip((g.XS - a[0]) / (b[0] - a[0]), 0, 1)
    edge = np.clip((420. - np.abs(g.YS)) / 170., 0, 1)
    ramp = np.where((g.XS >= a[0]) & (g.XS <= b[0]), step + (330. * (1 - q) - step) * edge, step)
    for i in range(180):
        if i % 2 == 0:
            g.heights(t, step + (ramp - step) * smooth(min(1., max(0., (i - 50) / 90))))
        t.frame()
    h = g.bumps(((-100., 0.), 1100., .55, 420.)) + rough(12, 55.)
    g.heights(t, h)
    t.settle(16)
    for i in range(180):
        if i >= 40 and i % 2 == 0:
            h = worn(h)
            g.heights(t, h)
        t.frame()
    flat, bumps = g.bumps(((-100., 0.), 1300., .9, 200.)), rough(21, 60.)
    for i in range(180):
        if i % 2 == 0:
            g.heights(t, flat + bumps * smooth(min(1., max(0., (i - 40) / 90))))
        t.frame()


def worn(h, steep=34., share=.22):
    """Thermal erosion: where the step to a neighbour is too steep, material slides down."""
    out = h.copy()
    for axis in (0, 1):
        for way in (1, -1):
            down = h - np.roll(h, way, axis)
            index = [slice(None)] * 2
            index[axis] = 0 if way == 1 else -1
            down[tuple(index)] = 0
            slide = np.clip(down - steep, 0, None) * share
            out -= slide
            out += np.roll(slide, -way, axis)
    return out


BUMP = ((-330., -30.), 900., .8, 300.)


def eyes(t):           # 29: from above the way looks free (0-119), at the eyes of a character a slope is in front (120-359), lowered (360-)
    blocked = g.hills() + g.bumps(BUMP)
    site(t, eye=(1900., 500., 3900.), look=(-300., 0., 0.), h=blocked, stuff='Layered', painted=g.road())
    low, ahead = (1500., 555., 175.), (-700., -20., 190.)
    t.hold(2.)
    path(t, (1900., 500., 3900.), low, 2.5, (-300., 0., 0.), ahead)
    t.hold(1.5)
    for i in range(150):
        if i % 2 == 0:
            g.heights(t, blocked - g.bumps(BUMP) * smooth(min(1., i / 120)))
        t.frame()
    t.hold(2.)


def unpainted(t):      # 36, 40: no layer info yet (0-179), Fill Layer for Grass (180-)
    site(t, stuff='Layered', h=g.hills())
    t.hold(3.)
    g.layers(t)
    paint(t, NONE)
    t.settle(20).hold(4.)


def painting(blend='advanced'):
    """41 and 39: Dirt is painted along the valley, the brush goes from the lower end to the upper one."""
    def take(t):
        h = g.hills()
        site(t, stuff='Layered', h=h, painted=NONE, blend=blend)
        n, dirt = 360, NONE
        ready(t, lambda: paint(t, g.road(), keep=blend == 'none'), lambda: paint(t, NONE, keep=blend == 'none'))
        for i in range(n + 60):
            q = min(1., i / n)
            at = g.along(1 - q)
            dirt = np.maximum(dirt, g.dab(at, 260., .5))
            if i % 2 == 0 and i <= n:
                paint(t, dirt, keep=blend == 'none')
            ring(t, h, at, 260., on=i <= n)
            t.frame()
    return take


def edge(rich=None):
    """42, 45: close to the edge of the way. rich: the same place without and with normal maps, the sun low."""
    def take(t):
        at = g.along(.93)
        eye, look = (at[0] + 420., at[1] + 330., 330.), (at[0] + 30., at[1] + 60., 0.)
        kwargs = dict(eye=eye, look=look, h=g.hills(), painted=g.road(), sun=(-16., 205.) if rich is not None else (-22., 205.))
        site(t, stuff='Rich' if rich else 'Layered', **kwargs)
        path(t, eye, (eye[0] - 60., eye[1] + 90., eye[2]), 5., look, ease=linear)
    return take


def back(t):           # 43: the way is too wide (0-59); with Grass it gets narrow again
    h, wide = g.hills(), g.road(620.)
    site(t, stuff='Layered', h=h, painted=wide)
    dirt = wide
    ready(t, lambda: paint(t, g.road()), lambda: paint(t, wide))
    t.hold(1.)
    for side in (1, -1):
        for i in range(150):
            q = i / 149
            x, y = g.along(1 - q)
            u, v = g.along(max(0., 1 - q - .02))
            far = math.hypot(u - x, v - y) or 1.
            at = (x - (v - y) / far * 520. * side, y + (u - x) / far * 520. * side)
            dirt = np.minimum(dirt, 1 - g.dab(at, 330., .5))
            if i % 2 == 0:
                paint(t, dirt)
            ring(t, h, at, 330.)
            t.frame()
    t.values.pop('Brush')
    t.hold(1.)


def beside(t):         # 44: from the side: while the way is painted, the outline of the hills stays
    h = g.hills()
    site(t, eye=(5200., -300., 520.), look=(-300., -100., 330.), fov=52., stuff='Layered', h=h, painted=NONE)
    ready(t, lambda: paint(t, g.road()), lambda: paint(t, NONE))
    for i in range(330):
        q = min(1., max(0., (i - 30) / 240))
        if i % 2 == 0:
            paint(t, g.road(end=1.) if q >= 1 else g.stroke([g.along(1 - q * k / 40) for k in range(41)], 260.) if q > 0 else NONE)
        t.frame()


def snowy(t):          # 47, 48: white on the hilltops (0-239), a pond is dug at the lower end (240-539)
    h = g.hills()
    site(t, stuff='Snowy', h=h, painted=g.road())
    paint(t, g.road(), NONE)
    cap = np.clip((np.abs(g.YS) - 420.) / 520., 0, 1)          # none on the way
    snow = lambda q: paint(t, g.road(), np.clip((h - (1000. - 570. * q)) / 170., 0, 1) * cap)
    ready(t, *(lambda q=q: snow(q) for q in (.3, .55, .8, 1., 0.)))
    for i in range(240):
        if i % 2 == 0:
            snow(smooth(min(1., max(0., (i - 40) / 140))))
        t.frame()
    at, size, top = (1110., -350.), 550., -30.          # the water stands just below the lowest rim (the ground is at 0 there)
    shape(t, 'Water', TUBE, (*at, top - 50.), scale=(12., 12., 1.), Color=(.02, .12, .2), Metallic=0., Roughness=.06)
    for i in range(240):
        q = smooth(min(1., i / 180))
        now = h - g.dab(at, size, .7) * 310. * q
        if i % 2 == 0:
            g.heights(t, now)
        ring(t, now, at, size, .7, on=i < 200)
        t.frame()
    t.hold(1.)


def basin(t, at=g.FOUNTAIN):
    from takes_4_1 import mine
    from takes_4_2 import pair, turns
    x, y, z = at
    shape(t, 'Rim', TUBE, (x, y, z + 14), scale=(6., 6., .28), Color=(.21, .22, .24), Metallic=0., Roughness=.75)
    shape(t, 'Pool', TUBE, (x, y, z + 14.6), scale=(5.62, 5.62, .28), Color=(.012, .03, .05), Metallic=0., Roughness=.12)
    for i, side in enumerate((-110., 110.)):
        shape(t, f'Spout{i}', TUBE, (x, y + side, z + 40), scale=(.24, .24, .46), Color=(.21, .22, .24), Metallic=0., Roughness=.6)
    pair(t)
    t.fx('place', 'Jet', 'Duet', x, y, z + 64.)
    return t


def ending(t):         # 2, 50: evening; along the way down to the fountain
    h = g.hills()
    site(t, eye=(-2650., -40., 830.), look=(-900., 0., 330.), fov=62., stuff='Layered', h=h, painted=g.road(), sun=(-7., -150.))
    basin(t)
    t.settle(150)
    n = 600
    for i in range(n):
        q = smooth(i / (n - 1)) * .86
        x, y = g.along(q)
        u, v = g.along(min(1., q + .13))
        eye = (x - 200 * (1 - q), y, g.height_at(h, x, y) + 300 - 60 * q)
        aim = mix((u, v, g.height_at(h, u, v) + 130), (*g.FOUNTAIN[:2], 170.), smooth(min(1., q / .75)))
        t.cam(eye, aim, fov=62.)
        t.frame()


TAKES = {'4.3-roll': rolls('Layered', g.road()), '4.3-stay': stays, '4.3-bare': rolls('Meadow'), '4.3-net': net, '4.3-floor': fight, '4.3-flat': fresh, '4.3-raise': raising, '4.3-whole': whole,
         '4.3-size': sizes, '4.3-falloff': falloffs, '4.3-hills': two_hills, '4.3-smooth': smoothing, '4.3-flatten': flattening, '4.3-tools': others, '4.3-eye': eyes, '4.3-black': unpainted,
         '4.3-paint': painting(), '4.3-sum': painting('none'), '4.3-edge': edge(), '4.3-plain': edge(False), '4.3-rich': edge(True), '4.3-back': back, '4.3-side': beside, '4.3-snow': snowy, '4.3-end': ending}
