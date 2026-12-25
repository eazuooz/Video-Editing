"""Lesson 4.3: a landscape of 57 x 57 points one metre apart (section size 7 x 7, 1 section, 8 x 8 components).

Heights (cm) and layer weights (0..1) are computed here with the brush formulas of the editor and handed to Stage.cpp inside its
lines, so that the lesson's drawings and the rolling ball use the same numbers as the picture. The usual camera stands at the
lower end of the way and looks up the valley: +y is on the left of the screen, -y on the right.
"""
import base64
import zlib

import numpy as np

from surfaces import graph

QUADS, SECTIONS, COMPONENTS, STEP = 7, 1, 8, 100.
POINTS = QUADS * SECTIONS * COMPONENTS + 1
HALF = (POINTS - 1) * STEP / 2
TEXTURES = '/Game/StarterContent/Textures/'
YS, XS = np.mgrid[0:POINTS, 0:POINTS].astype(float) * STEP - HALF          # world position of every point


def flat():
    return np.zeros((POINTS, POINTS))


def falloff(distance, size, share):
    """FLandscapeBrushCircle_Smooth: full strength inside, then a smooth step down to the edge. size is the radius in cm."""
    inner, soft = (1 - share) * size, share * size
    y = np.where(distance < inner, 1., np.clip(1 - (distance - inner) / soft, 0, 1) if soft > 0 else 0.)
    return y * y * (3 - 2 * y)


def dab(at, size=1000., share=.5):
    return falloff(np.hypot(XS - at[0], YS - at[1]), size, share)


def stroke(points, size, share=.5):
    """How strongly a brush that is drawn along these points touches every point of the ground."""
    return np.max([dab(p, size, share) for p in points], axis=0)


def height_at(h, x, y):
    i, j = np.clip((x + HALF) / STEP, 0, POINTS - 1.001), np.clip((y + HALF) / STEP, 0, POINTS - 1.001)
    a, b, u, v = int(i), int(j), i - int(i), j - int(j)
    return float((h[b, a] * (1 - u) + h[b, a + 1] * u) * (1 - v) + (h[b + 1, a] * (1 - u) + h[b + 1, a + 1] * u) * v)


def _packed(data):
    return base64.b64encode(zlib.compress(data.tobytes(), 9)).decode()


def new(t, name='Ground', z=0.):
    return t.do(f'land new {name} {QUADS} {SECTIONS} {COMPONENTS} {COMPONENTS} 0 0 {z} {STEP} {STEP} 100')


def heights(t, h, name='Ground'):
    return t.do(f'land height {name} ' + _packed(np.clip(np.rint(32768 + h * 1.28), 0, 65535).astype('<u2')))


def weight(t, layer, w, name='Ground'):
    return t.do(f'land weight {name} {layer} ' + _packed(np.clip(np.rint(w * 255), 0, 255).astype(np.uint8)))


def layers(t, blend='advanced', name='Ground', which=('Grass', 'Dirt')):
    return t.do(*(f'land layer {name} {x} {blend}' for x in which))


def meadow(t, name='Meadow'):
    """MyLandscapeMaterial1 of the first half: the grass texture straight into Base Color."""
    return graph(t, name, 'Opaque', [('Grass', 'TextureSample')], [('Grass', 'RGB', 'BaseColor')], [('Grass', 'Texture', TEXTURES + 'T_Ground_Grass_D.T_Ground_Grass_D')])


def layered(t, name='Layered', full=False, snow=False):
    """The same material with LandscapeLayerBlend; full adds the normal maps, snow a white layer."""
    two = '(' + ','.join(f'(LayerName="{x}",BlendType=LB_WeightBlend,PreviewWeight=0.0)' for x in (('Grass', 'Dirt', 'Snow') if snow else ('Grass', 'Dirt'))) + ')'
    pictures = [('Grass', 'T_Ground_Grass_D'), ('Gravel', 'T_Ground_Gravel_D')]
    nodes = [('Grass', 'TextureSample'), ('Gravel', 'TextureSample'), ('Blend', 'LandscapeLayerBlend')]
    links = [('Grass', 'RGB', 'Blend', 'Layer_Grass'), ('Gravel', 'RGB', 'Blend', 'Layer_Dirt'), ('Blend', '-', 'BaseColor')]
    values = [('Blend', 'Layers', two), *((n, 'Texture', f'{TEXTURES}{f}.{f}') for n, f in pictures)]
    if snow:
        nodes += [('White', 'Constant3Vector')]
        links += [('White', '-', 'Blend', 'Layer_Snow')]
        values += [('White', 'Constant', '(R=0.82,G=0.86,B=0.92,A=1)')]
    if full:
        nodes += [('GrassN', 'TextureSample'), ('GravelN', 'TextureSample'), ('Bumps', 'LandscapeLayerBlend')]
        links += [('GrassN', 'RGB', 'Bumps', 'Layer_Grass'), ('GravelN', 'RGB', 'Bumps', 'Layer_Dirt'), ('Bumps', '-', 'Normal')]
        values += [('Bumps', 'Layers', two), ('GrassN', 'Texture', TEXTURES + 'T_Ground_Grass_N.T_Ground_Grass_N'), ('GravelN', 'Texture', TEXTURES + 'T_Ground_Gravel_N.T_Ground_Gravel_N'),
                   ('GrassN', 'SamplerType', 'SAMPLERTYPE_Normal'), ('GravelN', 'SamplerType', 'SAMPLERTYPE_Normal')]
    return graph(t, name, 'Opaque', nodes, links, values)


def cover(t, material, name='Ground'):
    return t.do(f'land material {name} @{material}')


# --- the ground of this lesson: two hills, a valley that leads down between them, a level place for the fountain ----------------

LEFT = [((-1150., 1450.), 1500., .9, 430.), ((-800., 1950.), 950., .9, 240.), ((-2150., 1700.), 900., 1., 160.)]         # (middle, brush size, falloff, height)
RIGHT = [((150., -1550.), 1700., .9, 560.), ((500., -2000.), 1000., .9, 300.), ((-1850., -1900.), 1200., 1., 280.)]
START = (-2270., -20.)          # where the way begins and the ball is let go


def bumps(*dabs):
    return sum((dab(at, size, share) * high for at, size, share, high in dabs), flat())


def slope(high=520.):
    """The end where the way begins is higher; it runs out into the level place."""
    q = np.clip((XS - START[0] + 250) / 3420., 0, 1)
    return high * (1 - q) ** 1.5


def hills():
    return bumps(*LEFT) + bumps(*RIGHT) + slope()


def roll(h, at, seconds, radius=60., push=(0., 0.), drag=.02, grass=.3):
    """Where a ball lies that is let go on this ground: gravity along the slope, rolling resistance and grass that
    brakes with the speed, 60 pictures a second.
    A solid ball that rolls takes 5/7 of the pull. Returns [(x, y, z of its middle, distance rolled)]."""
    x, y, vx, vy, far, out = *at, *push, 0., []
    for i in range(round(seconds * 60)):
        out.append((x, y, height_at(h, x, y) + radius, far))
        for _ in range(4):
            dt = 1 / 240
            gx = (height_at(h, x + 40, y) - height_at(h, x - 40, y)) / 80
            gy = (height_at(h, x, y + 40) - height_at(h, x, y - 40)) / 80
            speed, pull = np.hypot(vx, vy), 980 * 5 / 7
            ax, ay = -pull * gx - grass * vx, -pull * gy - grass * vy
            if speed > 1:
                ax, ay = ax - pull * drag * vx / speed, ay - pull * drag * vy / speed
            elif np.hypot(ax, ay) <= pull * drag:
                vx = vy = ax = ay = 0.
            vx, vy = vx + ax * dt, vy + ay * dt
            x, y, far = x + vx * dt, y + vy * dt, far + np.hypot(vx, vy) * dt
    return out


BALL = roll(hills(), START, 14, grass=.15)                                   # the ball of the opening: 14 seconds
WAY = np.array([p[:2] for p in BALL if p[0] < 1950.])                        # the way is painted where the ball went
FOUNTAIN = (2330., 820., 0.)


def along(q):
    """A point of the way, q = 0..1."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(WAY, axis=0).T))]
    s = np.clip(q, 0, 1) * d[-1]
    return float(np.interp(s, d, WAY[:, 0])), float(np.interp(s, d, WAY[:, 1]))


def road(size=260., share=.5, end=1.):
    return stroke([along(q) for q in np.linspace(0, end, max(2, round(90 * end)))], size, share)
