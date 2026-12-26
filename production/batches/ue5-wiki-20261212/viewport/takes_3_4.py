"""Lesson 3.4: image files on a flat wall. Color, holes, slopes, height. Materials in surfaces.py."""
import math

from film import mix, smooth
from surfaces import BLACK, around_at, bricks, evening, fade, file, orbit, picture, shape, solid, tiles, tune
from takes_1_2 import CHAIR, CUBE, linear, path
from takes_2_1 import BALL, STEEL, add, bare

BOX = (1.2, 1.2, 1.2)
SOFT = 'set DirectionalLight.DirectionalLightComponent.Intensity 4'
LOOK = (0., 0., 100.)
FRONT = (-255., -30., 125.)
ALL = dict(U=1., V=1., Print=1., Bumpy=1., Rough=1., Ratio=.05, Which=1., Loose=0., Deep=0.)
ONLY_COLOR = {**ALL, 'Bumpy': 0., 'Rough': 0., 'Ratio': 0.}


def wall(t, name='Wall', y=0., stuff='@Bricks', wide=2., **values):
    """A flat sheet, 8 cm thick and 2 m high."""
    return shape(t, name, CUBE, (0, y, 100), (0, 0, 0), (.08, wide, 2.), stuff, **({**ALL, **values} if stuff == '@Bricks' else values))


def day(t, eye=FRONT, target=LOOK):
    return bare(t, eye, target) and t.do(SOFT)


def bulb(t, name, at, power=5.):
    """A small shining ball with a lamp in it."""
    t.do(f'actor {name} /Script/Engine.PointLight {at[0]:.1f} {at[1]:.1f} {at[2]:.1f}')
    for prop, value in (('IntensityUnits', 'Candelas'), ('Intensity', power), ('AttenuationRadius', 420), ('LightColor', '(R=255,G=226,B=184,A=255)'), ('SourceRadius', 3)):
        t.do(f'set {name}.PointLightComponent.{prop} {value}')
    shape(t, name + '_ball', BALL, at, scale=(.07, .07, .07), Color=(1., .78, .45), Metallic=0., Roughness=1., Glow=25.)
    return t.do(f'set {name}_ball.StaticMeshComponent.CastShadow False')


def carry(t, name, at):
    return t.do(f'loc {name} {at[0]:.2f} {at[1]:.2f} {at[2]:.2f}', f'loc {name}_ball {at[0]:.2f} {at[1]:.2f} {at[2]:.2f}')


def ring(y, turns, radius=64., away=-62.):
    a = 2 * math.pi * turns
    return away, y - radius * math.cos(a), 100 + radius * math.sin(a)


def dark(t, eye, target=LOOK):
    solid(t)
    bare(t, eye, target)
    return evening(t, .1, .4)


def drift(t, seconds, a=FRONT, b=(-255., 30., 125.), target=LOOK):
    return path(t, a, b, seconds, target, ease=linear)


def hook(t):           # 1, 26, 33: two walls, a lamp circles in front of each (0-359), then the camera shows how thin they are (360-509)
    bricks(t)
    a, b, c = (-300., -40., 125.), (-300., 40., 125.), (-150., 330., 165.)
    dark(t, a)
    wall(t, 'Left', -108., **{k: ONLY_COLOR[k] for k in ('Bumpy', 'Rough', 'Ratio')})
    wall(t, 'Right', 108.)
    bulb(t, 'One', ring(-108., 0)), bulb(t, 'Two', ring(108., 0))
    t.settle(90)

    def step(q, now):
        carry(t, 'One', ring(-108., now / 3)), carry(t, 'Two', ring(108., now / 3))
        t.cam(tuple(mix(a, b, q)), LOOK)
    t.play(6., step, linear)

    def aside(q, now):
        carry(t, 'One', ring(-108., 2 + now / 3)), carry(t, 'Two', ring(108., 2 + now / 3))
        t.cam(tuple(mix(b, c, q)), LOOK)
    t.play(2.5, aside)


def dress(t):          # 2, 3, 8: plain clay (0-89), the picture appears (90-149), with it (150-359)
    bricks(t)
    day(t)
    wall(t, **{**ONLY_COLOR, 'Print': 0.}).settle(80)
    drift(t, 1.5, FRONT, (-255., -14., 125.))
    t.play(1., lambda q, _: tune(t, 'Wall', Print=q), linear)
    drift(t, 3.5, (-255., -14., 125.), (-255., 40., 125.))


def grey(t):           # 10: brick and oak in all colors (0-59), only their R (60-239), all again (240-329)
    picture(t, 'Beveled', file('T_Brick_Clay_Beveled_D')), picture(t, 'Oak', file('T_Wood_Oak_D'))
    day(t, (-300., -30., 125.))
    wall(t, 'Wall', -108., '@Beveled', Grey=0.)
    wall(t, 'Wood', 108., '@Oak', Grey=0.).settle(80)
    for on, seconds, a, b in ((0., 1., -30., -20.), (1., 3., -20., 14.), (0., 1.5, 14., 30.)):
        for name in ('Wall', 'Wood'):
            tune(t, name, Grey=on)
        t.settle(6)
        drift(t, seconds, (-300., a, 125.), (-300., b, 125.))


def swap(t):           # 11: brick (0-89), steel (90-179), oak (180-269), brick (270-359)
    for name, texture in (('Beveled', 'T_Brick_Clay_Beveled_D'), ('Steel', 'T_Metal_Steel_D'), ('Oak', 'T_Wood_Oak_D')):
        picture(t, name, file(texture))
    day(t)
    wall(t, stuff='@Beveled').settle(80)
    for i, name in enumerate(('Beveled', 'Steel', 'Oak', 'Beveled')):
        t.do(f'mat Wall 0 @{name}').settle(20)
        drift(t, 1.5, (-255., -30. + 15 * i, 125.), (-255., -15. + 15 * i, 125.))


def far(t):            # 13: near (0-59), away (60-299), far (300-359)
    picture(t, 'Beveled', file('T_Brick_Clay_Beveled_D'))
    a, b = (-190., -20., 110.), (-1700., -60., 260.)
    day(t, a)
    wall(t, stuff='@Beveled').settle(80)
    t.hold(1.)
    path(t, a, b, 4., LOOK)
    t.hold(1.)


def tile(t):           # 14-17: once (0-89), U to 2 (90-149), 2 (150-239), back (240-269), once (270-299), V to 2 (300-359), 2 (360-449)
    picture(t, 'Beveled', file('T_Brick_Clay_Beveled_D'))
    day(t)
    wall(t, stuff='@Beveled', U=1., V=1.).settle(80)
    t.hold(1.5)
    for prop in 'UV':
        t.play(1., lambda q, _: tune(t, 'Wall', **{prop: 1 + q}), smooth)
        t.hold(1.5)
        if prop == 'U':
            t.play(.5, lambda q, _: tune(t, 'Wall', U=2 - q), smooth)
            t.hold(.5)


def stretch(t):        # 18: wide 2 m (0-59), pulled to 4 m (60-179), hold (180-239), U to 2 (240-299), hold (300-419)
    picture(t, 'Beveled', file('T_Brick_Clay_Beveled_D'))
    day(t, (-300., -40., 125.))
    wall(t, stuff='@Beveled', U=1., V=1.).settle(80)
    t.hold(1.)
    t.play(2., lambda q, _: t.put('Wall', scale=(.08, 2 + 2 * q, 2.)), smooth)
    t.hold(1.)
    t.play(1., lambda q, _: tune(t, 'Wall', U=1 + q), smooth)
    t.hold(2.)


def either(t):         # 20: the same slope as opacity and as opacity mask, a chair behind each
    fade(t, 'Half', 'Translucent'), fade(t, 'Cut', 'Masked')
    side, front, look = (-215., -300., 215.), (-350., 0., 120.), (30., 0., 58.)
    bare(t, side, look)
    for name, y in (('Chair_a', -105), ('Chair_b', 105)):
        t.do(f'mesh {name} {CHAIR} 110 {y} 0 0 180 0')
    shape(t, 'Glass', CUBE, (0, -80, 62), (0, 0, 0), (.02, 1.2, 1.2), '@Half')
    shape(t, 'Sheet', CUBE, (0, 80, 62), (0, 0, 0), (.02, 1.2, 1.2), '@Cut')
    t.settle(80)
    path(t, side, front, 2., look)
    path(t, front, (-350., 40., 120.), 4., look, ease=linear)


def holes(t):          # 2, 21, 25: around the cube with the chair behind it (0-299), the shape for bumping into (300-449)
    tiles(t)
    c = (0., 0., 62.)
    bare(t, around_at(c, 300., 118., 200.), c)
    t.do(f'mesh Chair_far {CHAIR} 160 10 0 0 180 0')
    shape(t, 'Box', CUBE, (0, 0, 60), (0, 0, 0), BOX, '@Tiles')
    t.settle(80)
    orbit(t, c, 300., 118., 200., 160., 5., ease=linear)
    t.do('view collision').settle(20)
    orbit(t, c, 300., 118., 160., 180., 2.5, ease=linear)
    t.do('view lit')


def rough(t):          # 28: only the roughness values: one for all (0-59), from M's R (60-209); as usual (210-329)
    bricks(t)
    day(t)
    wall(t, Rough=0.)
    t.do('view buffer Roughness').settle(80)
    t.hold(1.)
    tune(t, 'Wall', Rough=1.).settle(10)
    drift(t, 2.5, FRONT, (-255., 0., 125.))
    t.do('view lit').settle(20)
    drift(t, 2., (-255., 0., 125.), (-255., 26., 125.))


def flat(t):           # 30: a lamp in front of a plain sheet
    bricks(t)
    dark(t, FRONT)
    wall(t, Print=0., Bumpy=0., Rough=0., Ratio=0.)
    bulb(t, 'One', ring(0., 0)).settle(90)
    t.play(6., lambda q, now: carry(t, 'One', ring(0., now / 3)), linear)


def normal(t):         # 29, 31, 32, 33: with N (0-179), without it (180-359), with it (360-539)
    bricks(t)
    dark(t, FRONT)
    wall(t, Ratio=0.)
    bulb(t, 'One', ring(0., 0)).settle(90)
    for i, on in enumerate((1., 0., 1.)):
        tune(t, 'Wall', Bumpy=on).settle(8)
        t.play(3., lambda q, now, i=i: carry(t, 'One', ring(0., i + now / 3)), linear)


def deep(t):           # 35: a ball that looks out of the wall by a few centimetres; usual (0-149), M's B times 10 into the pixel depth offset (150-359)
    bricks(t)
    a, b, look = (-135., -70., 128.), (-140., -30., 134.), (-4., 0., 100.)
    day(t, a, look)
    wall(t, Ratio=0.)
    add(t, 'Ball', BALL, (68, 0, 100), scale=(1.8, 1.8, 1.8), mat=STEEL)
    t.do('set Wall.StaticMeshComponent.CastShadow False')            # moved back, it would lie in its own shadow
    t.settle(80)
    path(t, a, tuple(mix(a, b, .4)), 2.5, look, ease=linear)
    tune(t, 'Wall', Deep=10.).settle(12)
    path(t, tuple(mix(a, b, .4)), b, 3.5, look, ease=linear)


def slant(t):          # 36, 45: along the wall. ratio 0.05 (0-149), 0 (150-329), 0.05 (330-509)
    bricks(t)
    a, b, look = (-92., -150., 150.), (-92., -120., 118.), (0., 14., 96.)
    day(t, a, look)
    wall(t).settle(80)
    for i, (ratio, seconds) in enumerate(((.05, 2.5), (0., 3.), (.05, 3.))):
        tune(t, 'Wall', Ratio=ratio).settle(10)
        path(t, *((a, b) if i % 2 == 0 else (b, a)), seconds, look, ease=smooth)


def slide(t):          # 46: while the camera walks by: ratio 0.3 (0-239), back to 0.05 (240-299), 0.05 (300-419)
    bricks(t)
    a, b, look = (-130., -150., 130.), (-130., 110., 130.), (0., 0., 98.)
    day(t, a, look)
    wall(t, Ratio=.3).settle(80)
    path(t, a, b, 4., look, ease=linear)
    t.play(1., lambda q, _: tune(t, 'Wall', Ratio=mix(.3, .05, q)), linear)
    path(t, b, (-130., 20., 130.), 2., look)


def loose(t):          # 43, 49: every picture reads the moved place (0-119), only D does (120-299), all again (300-389)
    bricks(t)
    a, b, look = (-105., -120., 150.), (-105., -90., 130.), (0., 6., 98.)
    day(t, a, look)
    wall(t, Ratio=.09).settle(80)
    for off, seconds, (p, q) in ((0., 2., (a, b)), (1., 3., (b, a)), (0., 1.5, (a, b))):
        tune(t, 'Wall', Loose=off).settle(10)
        path(t, p, q, seconds, look)


def edge(t):           # 47: the end of the wall against the sky
    bricks(t)
    a, b, look = (-85., 20., 150.), (-60., 40., 170.), (0., 96., 172.)
    day(t, a, look)
    wall(t).settle(80)
    path(t, a, b, 5., look)


def final(t):          # 48, 50: the finished wall and its lamp; U 1 (0-119), to 2 (120-179), 2 (180-419)
    bricks(t)
    dark(t, FRONT)
    wall(t)
    bulb(t, 'One', ring(0., 0)).settle(90)

    def step(q, now):
        carry(t, 'One', ring(0., now / 3.5))
        tune(t, 'Wall', U=1 + smooth(now - 2))
    t.play(7., step, linear)


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

def build(t):          # 39: the color only (0-149), with N (150-329), with M as well (330-539)
    bricks(t)
    dark(t, FRONT)
    wall(t, **{**ONLY_COLOR, 'Ratio': 0.})
    bulb(t, 'One', ring(0., 0)).settle(90)
    for i, (values, seconds) in enumerate(((dict(), 2.5), (dict(Bumpy=1.), 3.), (dict(Rough=1.), 3.5))):
        tune(t, 'Wall', **values).settle(8)
        first = (0., 2.5, 5.5)[i]
        t.play(seconds, lambda q, now: carry(t, 'One', ring(0., (first + now) / 3)), linear)


def leaf(t):           # 31: a bush (0-119), its triangles (120-209), close to a leaf (210-359)
    from takes_1_2 import room
    bare(t, (-230., -110., 150.), (0., 0., 62.))
    for i, (x, y, turn) in enumerate(((0, 0, 0), (60, 150, 70), (90, -140, 140))):
        t.do(f'mesh Bush{i} /Game/StarterContent/Props/SM_Bush.SM_Bush {x} {y} 0 0 {turn} 0')
    t.settle(60)
    path(t, (-230., -110., 150.), (-215., -60., 140.), 2., (0., 0., 62.), ease=linear)
    t.do('view wireframe').settle(24)
    t.gain = 2.
    path(t, (-215., -60., 140.), (-205., -30., 134.), 1.5, (0., 0., 62.), ease=linear)
    t.gain = 1.
    t.do('view lit').settle(24)
    path(t, (-205., -30., 134.), (-92., -20., 96.), 2.5, (0., 0., 66.))


def floor(t):          # 59: planks far too wide (0-89), narrower (90-209), as they should be (210-359)
    picture(t, 'Planks', file('T_Wood_Floor_Walnut_D'))
    from takes_1_2 import A, B, TABLE
    bare(t, (-350., -170., 215.), (0., 0., 40.))
    shape(t, 'Wood', '/Engine/BasicShapes/Plane.Plane', (0, 0, 2), scale=(10., 10., 1.), stuff='@Planks', U=.25, V=.25, Grey=0.)
    t.do(f'mesh Table {TABLE} 0 0 2', f'mesh Chair_A {CHAIR} {A[0]} {A[1]} 2 0 90 0', f'mesh Chair_B {CHAIR} {B[0]} {B[1]} 2 0 -90 0').settle(80)
    t.hold(1.5)
    t.play(2., lambda q, _: tune(t, 'Wood', U=mix(.25, 1.5, q), V=mix(.25, 1.5, q)), smooth)
    t.hold(2.5)


NEW = {'3.4-build': build, '3.4-leaf': leaf, '3.4-floor': floor}
TAKES = {'3.4-hook': hook, '3.4-dress': dress, '3.4-grey': grey, '3.4-swap': swap, '3.4-far': far, '3.4-tile': tile, '3.4-stretch': stretch, '3.4-either': either, '3.4-holes': holes,
         '3.4-rough': rough, '3.4-flat': flat, '3.4-normal': normal, '3.4-deep': deep, '3.4-slant': slant, '3.4-slide': slide, '3.4-loose': loose, '3.4-edge': edge, '3.4-final': final}
FILL = {f'3.4-{n}': dict(icons=False) for n in 'dress grey swap tile stretch either holes rough flat normal final hook'.split()}

TAKES |= NEW
