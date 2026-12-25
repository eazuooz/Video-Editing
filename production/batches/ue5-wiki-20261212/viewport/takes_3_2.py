"""Lesson 3.2: metal, roughness, own light and glass on the same red sphere and cube. Materials in surfaces.py."""
from film import mix, smooth
from surfaces import GOLD_, RED, around_at, clear, evening, orbit, shape, sky, solid, tune, window
from takes_1_2 import CHAIR, CUBE, linear, path
from takes_2_1 import BALL, bare

MID = (0., 0., 60.)
BIG = (1.2, 1.2, 1.2)


def one(t, eye=(-250., -30., 95.), **values):
    """One large sphere with the window in front of it."""
    solid(t)
    bare(t, eye, MID)
    window(t)
    shape(t, 'Ball', BALL, MID, scale=BIG, Color=RED, **values)
    return t.settle(70)


def hook(t):           # 1, 2, 45: one color, two surfaces
    solid(t)
    bare(t, (-330., -70., 120.), (0., 0., 56.))
    window(t, (-320., -260., 300.))
    shape(t, 'Rubber', BALL, (0, -78, 60), scale=BIG, Color=RED, Metallic=0., Roughness=.85)
    shape(t, 'Ornament', BALL, (0, 78, 60), scale=BIG, Color=RED, Metallic=1., Roughness=.08)
    t.settle(70)
    orbit(t, (0., 0., 56.), 337., 120., 192., 168., 8., ease=linear)


def metal(t):          # 4, 8, 9: not metal (0-89), metal (90-269), the usual roughness 0.5
    one(t, Metallic=0., Roughness=.5)
    t.hold(1.5)
    tune(t, 'Ball', Metallic=1.)
    t.hold(3.)


def level(t):          # 10: follow the bright part on the sphere and on the cube
    solid(t)
    c = (0., 0., 52.)
    bare(t, around_at(c, 360., 165., 205.), c)
    window(t)
    shape(t, 'Ball', BALL, (0, -85, 50), Color=RED, Metallic=1., Roughness=.35)
    shape(t, 'Box', CUBE, (0, 85, 50), (0, 28, 0), Color=RED, Metallic=1., Roughness=.35)
    t.settle(70)
    t.hold(2.)
    orbit(t, c, 360., 165., 205., 140., 5.5)


def dark(t):           # 11: with the sky (0-149), without it (150-329), with it again (330-449)
    solid(t)
    bare(t, (-250., -30., 95.), MID)
    shape(t, 'Ball', BALL, MID, scale=BIG, Color=RED, Metallic=1., Roughness=.2)
    t.settle(70)
    path(t, (-250., -30., 95.), (-250., 0., 95.), 2.5, MID, ease=linear)
    sky(t, False).settle(50)
    path(t, (-250., 0., 95.), (-250., 30., 95.), 3., MID, ease=linear)
    sky(t, True).settle(50)
    path(t, (-250., 30., 95.), (-250., 50., 95.), 2., MID, ease=linear)


def slide(t):          # 14: roughness 0 (0-119), rising to 1 (120-359), 1 (360-419)
    one(t, Metallic=1., Roughness=.02)
    t.hold(2.)
    t.play(4., lambda q, _: tune(t, 'Ball', Roughness=mix(.02, 1., q)), linear)
    t.hold(1.)


def trio(t):           # 15, 16: shiny metal, dull metal, plastic
    solid(t)
    bare(t, (-400., -80., 140.), (0., 0., 56.))
    window(t, (-320., -260., 300.))
    for name, y, m, r in (('Shiny', -140, 1., .04), ('Dull', 0, 1., .8), ('Plastic', 140, 0., .5)):
        shape(t, name, BALL, (0, y, 60), scale=BIG, Color=RED, Metallic=m, Roughness=r)
    t.settle(70)
    orbit(t, (0., 0., 56.), 408., 140., 191., 172., 7., ease=linear)


def both(t):           # 17: one number for two inputs
    one(t, Metallic=0., Roughness=.02)
    t.hold(1.)
    t.play(2.5, lambda q, _: tune(t, 'Ball', Metallic=mix(0., 1., q), Roughness=mix(.02, 1., q)), linear)
    t.play(2.5, lambda q, _: tune(t, 'Ball', Metallic=mix(1., 0., q), Roughness=mix(1., .02, q)), linear)


def rough(t):          # 18-20: not metal, roughness 0.5 (0-59), 0.1 (60-149), up to 0.8 (150-329), 0.8 (330-389)
    one(t, Metallic=0., Roughness=.5)
    t.hold(1.)
    tune(t, 'Ball', Roughness=.1)
    t.hold(1.5)
    t.play(3., lambda q, _: tune(t, 'Ball', Roughness=mix(.1, .8, q)), linear)
    t.hold(1.)


def ornament(t):       # 21, 22: roughness 0.1, not metal (0-59), metal (60-209), up to 0.8 (210-389), 0.8 (390-449)
    one(t, Metallic=0., Roughness=.1)
    t.hold(1.)
    tune(t, 'Ball', Metallic=1.)
    t.hold(2.5)
    t.play(3., lambda q, _: tune(t, 'Ball', Roughness=mix(.1, .8, q)), linear)
    t.hold(1.)


def gold(t):           # 23: left stays at 0.13, right 0.13 (0-89), up to 0.9 (90-329), 0.9 (330-419)
    solid(t)
    bare(t, (-330., 0., 120.), (0., 0., 56.))
    window(t, (-320., -260., 300.))
    for name, y in (('Left', -78), ('Right', 78)):
        shape(t, name, BALL, (0, y, 60), scale=BIG, Color=GOLD_, Metallic=1., Roughness=.13)
    t.settle(70)
    t.hold(1.5)
    t.play(4., lambda q, _: tune(t, 'Right', Roughness=mix(.13, .9, q)), linear)
    t.hold(1.5)


def chair(t):          # 24: as usual (0-179), only the metallic values (180-479)
    a, b, c = (-190., -120., 120.), (-215., -70., 125.), (-225., 30., 130.)
    bare(t, a, (0., 0., 55.))
    t.do(f'mesh Chair {CHAIR} 0 0 0 0 205 0').settle(70)
    path(t, a, b, 3., (0., 0., 55.), ease=linear)
    t.do('view buffer Metallic').settle(24)
    path(t, b, c, 5., (0., 0., 55.), ease=linear)
    t.do('view lit')


def glow(t):           # 26, 27: by day, little light from the sky. bright side without and with light (0-59, 60-119), walk to the shaded side (120-239), light on at 270, to 389
    solid(t)
    c = MID
    bare(t, around_at(c, 250., 95., 215.), c)
    evening(t, 6., .12)
    shape(t, 'Ball', BALL, MID, scale=BIG, Color=RED, Metallic=0., Roughness=.5, Glow=0.)
    t.settle(80)
    t.hold(1.)
    tune(t, 'Ball', Glow=1.)
    t.hold(1.)
    tune(t, 'Ball', Glow=0.)
    orbit(t, c, 250., 95., 215., 118., 2.)
    t.hold(.5)
    tune(t, 'Ball', Glow=1.)
    t.hold(2.)


def bright(t):         # 28, 31-33: times 1 (0-89), 10 (90-179), 30 (180-269), 100 (270-389), 10 again (390-479)
    solid(t)
    bare(t, (-300., -60., 110.), MID)
    evening(t, .25, .2)
    shape(t, 'Ball', BALL, MID, scale=BIG, Color=RED, Metallic=0., Roughness=.5, Glow=1.)
    t.do(f'mesh Chair_far {CHAIR} 60 -150 0 0 40 0', f'mesh Chair_near {CHAIR} 70 150 0 0 -60 0')
    t.settle(90)
    for value, seconds in ((1., 1.5), (10., 1.5), (30., 1.5), (100., 2.), (10., 1.5)):
        tune(t, 'Ball', Glow=value).settle(20)
        t.hold(seconds)


def glass(t):          # 35: opacity 1 (0-149), down to 0 (150-269), 0 (270-329), up to 0.5 (330-389), 0.5 (390-479)
    clear(t)
    bare(t, (-330., -20., 130.), (0., 0., 52.))
    t.do(f'mesh Chair_far {CHAIR} 150 12 0 0 180 0')
    shape(t, 'Box', CUBE, (0, 0, 50), (0, 18, 0), stuff='@Clear', Color=RED, Opacity=1.)
    t.settle(70)
    t.hold(2.5)
    t.play(2., lambda q, _: tune(t, 'Box', Opacity=mix(1., 0., q)), linear)
    t.hold(1.)
    t.play(1., lambda q, _: tune(t, 'Box', Opacity=mix(0., .5, q)), linear)
    t.hold(1.5)


def behind(t):         # 41: the chair beside the cube (0-89), the camera moves (90-239), the chair behind it (240-359)
    clear(t)
    a, b = (-250., 260., 150.), (-330., -20., 130.)
    bare(t, a, (40., 0., 52.))
    t.do(f'mesh Chair_far {CHAIR} 150 12 0 0 180 0')
    shape(t, 'Box', CUBE, (0, 0, 50), (0, 18, 0), stuff='@Clear', Color=RED, Opacity=.5)
    t.settle(70)
    t.hold(1.5)
    path(t, a, b, 2.5, (40., 0., 52.), (0., 0., 52.))
    t.hold(2.)


def gone(t):           # 43: opacity to 0 (0-89), 0 (90-179), selected by name (180-329)
    clear(t)
    bare(t, (-330., -20., 130.), (0., 0., 52.))
    t.do(f'mesh Chair_far {CHAIR} 150 12 0 0 180 0')
    shape(t, 'Box', CUBE, (0, 0, 50), (0, 18, 0), stuff='@Clear', Color=RED, Opacity=.5)
    t.settle(70)
    t.play(1.5, lambda q, _: tune(t, 'Box', Opacity=mix(.5, 0., q)), linear)
    t.hold(1.5)
    t.do('select Box', 'gizmo move').settle(8)
    t.hold(2.5)
    t.do('select -', 'gizmo none')


def two(t):            # 44: one red, two materials
    solid(t)
    c = (0., 0., 52.)
    bare(t, around_at(c, 350., 160., 196.), c)
    window(t, (-320., -260., 300.))
    shape(t, 'Ball', BALL, (0, -85, 50), Color=RED, Metallic=1., Roughness=.1)
    shape(t, 'Box', CUBE, (0, 85, 50), (0, 28, 0), Color=RED, Metallic=0., Roughness=.8)
    t.settle(70)
    orbit(t, c, 350., 160., 196., 166., 6., ease=linear)


TAKES = {'3.2-hook': hook, '3.2-metal': metal, '3.2-level': level, '3.2-dark': dark, '3.2-slide': slide, '3.2-trio': trio, '3.2-both': both, '3.2-rough': rough,
         '3.2-ornament': ornament, '3.2-gold': gold, '3.2-chair': chair, '3.2-glow': glow, '3.2-bright': bright, '3.2-glass': glass, '3.2-behind': behind, '3.2-gone': gone, '3.2-two': two}
FILL = {n: {} for n in TAKES if n != '3.2-bright'}
