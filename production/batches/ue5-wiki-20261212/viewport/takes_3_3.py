"""Lesson 3.3: colors that change from place to place on a cube. Materials in surfaces.py."""
from film import mix, smooth
from surfaces import BLACK, BLUE, RED, TO_BLUE, TO_GREEN, TO_RED, WHITE, circle, diamond, line, orbit, places, pulse, shape, tune
from takes_1_2 import CHAIR, CUBE, linear, path
from takes_2_1 import BALL, bare

MID = (0., 0., 60.)
BIG = (1.2, 1.2, 1.2)
FRONT = (0, 0, 0)            # the cube's turn that shows a face with its start at the top left
STATUE = '/Game/StarterContent/Props/SM_Statue.SM_Statue'
FLOOR = '/Engine/BasicShapes/Plane.Plane'
CYAN = dict(Fixed=BLUE, Moves=TO_GREEN)
GREY = dict(Fixed=BLACK, Moves=WHITE)
MAGENTA = dict(Fixed=RED, Moves=TO_BLUE)


def drift(t, seconds, start=-20., end=20., eye=(-262., 0., 96.), target=MID):
    """The camera moves sideways a little so that a still pattern does not look like a picture."""
    return path(t, (eye[0], eye[1] + start, eye[2]), (eye[0], eye[1] + end, eye[2]), seconds, target, ease=linear)


def one(t, stuff, **values):
    bare(t, (-262., -20., 96.), MID)
    shape(t, 'Box', CUBE, MID, FRONT, BIG, stuff, **values)
    return t.settle(70)


def hook(t):           # 1, 2, 3, 51: a border and no border
    line(t)
    bare(t, (-330., -60., 110.), (0., 0., 58.))
    for name, y, hard in (('First', -84, 1.), ('Second', 84, 0.)):
        shape(t, name, CUBE, (0, y, 60), FRONT, BIG, '@Line', Hard=hard, **CYAN)
    t.settle(70)
    path(t, (-330., -60., 110.), (-330., 60., 110.), 8., (0., 0., 58.), ease=linear)


def move(t):           # 6: moved (30-149), turned (165-329)
    places(t)
    bare(t, (-330., -110., 190.), (0., 0., 50.))
    shape(t, 'Box', CUBE, (0, -90, 50), FRONT, stuff='@Places')
    t.do('select Box', 'gizmo move').settle(70)
    t.hold(.5)
    t.play(2., lambda q, _: t.put('Box', (0, mix(-90, 90, q), 50)), smooth)
    t.do('gizmo rotate').settle(4)
    t.hold(.25)
    t.play(2.75, lambda q, _: t.put('Box', rot=(0, FRONT[1] + mix(0, 140, q), 0)), smooth)
    t.hold(.5)
    t.do('select -', 'gizmo none')


def ball(t):           # 13-15: sphere (0-59), turned (60-239), cube (240-359), turned to a face that lies on its side (360-479), hold (480-539)
    places(t)
    bare(t, (-262., -20., 96.), MID)
    shape(t, 'Ball', BALL, MID, (0, 0, 0), BIG, '@Places')
    t.settle(70)
    t.hold(1.)
    t.play(3., lambda q, _: t.put('Ball', rot=(0, mix(0, 200, q), 0)), smooth)
    t.do('remove Ball')
    shape(t, 'Box', CUBE, MID, FRONT, BIG, '@Places')
    t.settle(40)
    drift(t, 2., -60, 20)
    t.play(2., lambda q, _: t.put('Box', rot=(0, FRONT[1] + mix(0, 90, q), 0)), smooth)
    t.hold(1.)


def across(t):         # 19 grey (0-149), 23 blue to cyan (150-299), 25 the same (300-389) and downward (390-509), 26 blue to magenta (510-659)
    line(t)
    one(t, '@Line', **GREY)
    drift(t, 2.5)
    tune(t, 'Box', **CYAN).settle(8)
    drift(t, 2.5)
    drift(t, 1.5, 20, 8)
    tune(t, 'Box', Down=1.).settle(8)
    drift(t, 2., 8, -8)
    tune(t, 'Box', Down=0., Moves=TO_RED).settle(8)
    drift(t, 2.5, -8, 20)


def diamonds(t):       # 28 falloff 1 (0-119), 29 up to 3 (120-269), 3 (270-329), 31 red, falloff 1 (330-569)
    diamond(t)
    one(t, '@Diamond', Falloff=1., **GREY)
    drift(t, 2.)
    t.play(2.5, lambda q, _: tune(t, 'Box', Falloff=mix(1., 3., q)), linear)
    t.hold(1.)
    tune(t, 'Box', Falloff=1., Fixed=BLACK, Moves=TO_RED).settle(8)
    orbit(t, MID, 262., 100., 184., 214., 4.)


def holes(t):          # 33: the same diamond in the base color and in the opacity
    diamond(t)
    diamond(t, 'DiamondClear', 'Translucent')
    bare(t, (-350., -60., 120.), (0., 0., 56.))
    for name, y in (('Chair_a', -80), ('Chair_b', 80)):
        t.do(f'mesh {name} {CHAIR} 160 {y} 0 0 180 0')
    shape(t, 'Black', CUBE, (0, -80, 60), FRONT, BIG, '@Diamond', Falloff=1., Fixed=BLACK, Moves=TO_RED)
    shape(t, 'Clear', CUBE, (0, 80, 60), FRONT, (.02, 1.2, 1.2), '@DiamondClear', Falloff=1., Fixed=RED, Moves=BLACK)
    t.settle(70)
    path(t, (-350., -60., 120.), (-350., 70., 120.), 6., (0., 0., 56.), ease=linear)


def circles(t):        # 39 (0-119), 40 density 3 to 8 (120-239), 8 (240-299), 41 radius .75 (300-329) to .5 (330-419), .5 (420-479), 42 to the left (480-569, -599), up (600-689, -779)
    circle(t)
    one(t, '@Circle', Across=.5, Down=.5, Radius=.75, Density=3., **MAGENTA)
    drift(t, 2.)
    t.play(2., lambda q, _: tune(t, 'Box', Density=mix(3., 8., q)), linear)
    t.hold(1.)
    tune(t, 'Box', Density=3.).settle(8)
    t.hold(.5)
    t.play(1.5, lambda q, _: tune(t, 'Box', Radius=mix(.75, .5, q)), linear)
    t.hold(1.)
    t.play(1.5, lambda q, _: tune(t, 'Box', Across=mix(.5, 0., q)), smooth)
    t.hold(.5)
    t.play(1.5, lambda q, _: tune(t, 'Box', Down=mix(.5, 0., q)), smooth)
    t.hold(1.5)


def grow(t):           # 45: the time itself as the radius
    circle(t)
    one(t, '@Circle', Across=.5, Down=.5, Radius=.02, Density=3., **MAGENTA)
    t.play(5., lambda q, _: tune(t, 'Box', Radius=.02 + 5 * q), linear)


def beat(t):           # 48: Lerp(0.25, 0.5) moved by the sine of the time
    circle(t)
    one(t, '@Circle', Across=.5, Down=.5, Radius=pulse(0), Density=3., **MAGENTA)
    t.play(6., lambda q, _: tune(t, 'Box', Radius=pulse(6 * q)), linear)


def area(t):           # 44: the range of a skill on the floor
    circle(t, 'Range', 'Translucent')
    bare(t, (-430., -120., 250.), (0., 0., 40.))
    t.do(f'mesh Statue {STATUE} 0 0 0 0 180 0')
    shape(t, 'Range', FLOOR, (0, 0, 1.5), (0, 0, 0), (5.2, 5.2, 1), '@Range', Across=.5, Down=.5, Radius=pulse(0), Density=8., Fixed=RED, Moves=BLACK)
    t.settle(70)
    orbit(t, (0., 0., 40.), 446., 250., 195., 165., 6., ease=linear)


def trio(t):           # 2, 50, 51: the three materials of the day; the circle beats
    line(t), diamond(t), circle(t)
    bare(t, (-400., -80., 130.), (0., 0., 56.))
    shape(t, 'Line', CUBE, (0, -145, 60), FRONT, BIG, '@Line', **CYAN)
    shape(t, 'Diamond', CUBE, (0, 0, 60), FRONT, BIG, '@Diamond', Falloff=1., Fixed=BLACK, Moves=TO_RED)
    shape(t, 'Circle', CUBE, (0, 145, 60), FRONT, BIG, '@Circle', Across=.5, Down=.5, Radius=pulse(0), Density=3., **MAGENTA)
    t.settle(70)
    def step(q, _):
        tune(t, 'Circle', Radius=pulse(8 * q))
        t.cam((-400., mix(-80., 80., q), 130.), (0., 0., 56.))
    t.play(8., step, linear)


TAKES = {'3.3-hook': hook, '3.3-move': move, '3.3-ball': ball, '3.3-across': across, '3.3-diamond': diamonds, '3.3-holes': holes, '3.3-circle': circles,
         '3.3-grow': grow, '3.3-beat': beat, '3.3-area': area, '3.3-trio': trio}
