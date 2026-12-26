"""Lesson 5.2: the colour of the cube, the camera that follows it, and the ball that nobody placed.

Location, colour and camera of every picture come from curves.py with the keys of the lesson. X runs to the right in the views from
the side. One round trip has 100 frames of the sequence = 200 pictures of the film. Pictures of the two cameras use their real field
of view of 90 degrees.
"""
import curves as c
from curves import CUTS, EARLY, HIGH, PARAMS, colour, first
from film import mix, smooth
from surfaces import evening, shape, tune
from takes_1_2 import CUBE
from takes_2_1 import BALL, add
from takes_5_1 import AIM, EYE, WHITE, run, stand

SPHERE, SMALL = '/Engine/EngineMeshes/Sphere.Sphere', (.21875,) * 3                  # the ball of DefaultPawn: 35 cm radius
BODY = '/Engine/EditorMeshes/MatineeCam_SM.MatineeCam_SM'                            # what the editor draws for a camera
SEAT = (0., 140., 100.)                                                              # where the ball waits, beside the cube
DIM = .5                                                                             # colour 1 on the cube: with more, the sun of the stage bleaches it


def paint(value):
    return tuple(DIM * v for v in value)


def cube(t, f=0., keys=PARAMS):
    shape(t, 'Cube', CUBE, (c.at(f), 0., 100.), Color=paint(colour(f, keys)), Roughness=.5)


def show(t, f, keys=PARAMS):
    t.put('Cube', loc=(c.at(f), 0., 100.))
    tune(t, 'Cube', Color=paint(colour(f, keys)))


def shoot_from(t, place, fov=90.):
    t.cam(place[0], turn=place[1], fov=fov)


def ball(t, loc=SEAT):
    add(t, 'DefaultPawn', SPHERE, loc, scale=SMALL)


def side(keys):
    """3, 21-23, 55: the round trip with its colours, seen from the side."""
    def film(t):
        stand(t)
        cube(t, 0., keys)
        t.settle(60)
        run(t, 400 / 60, lambda i: show(t, c.frame(i), keys))
    return film


DUSK = .7, .55


def lamps(t):          # 6: five lamps read one number: dark (0-89), brighter (90-239), bright (240-359)
    stand(t, (-560., -470., 185.), (150., 60., 120.), 62.)
    evening(t, *DUSK)
    for k in range(5):
        x = -230. + 260. * k
        shape(t, f'Post_{k}', '/Engine/BasicShapes/Cylinder.Cylinder', (x, 110., 105.), scale=(.09, .09, 2.1), Color=(.03, .03, .035), Roughness=.4)
        shape(t, f'Lamp_{k}', BALL, (x, 110., 226.), scale=(.36,) * 3, Color=(1., .62, .24), Roughness=.6, Glow=0.)
        t.do(f'set Lamp_{k}.StaticMeshComponent.CastShadow False', f'actor Light_{k} /Script/Engine.PointLight {x} 110 226')
        for prop, value in (('IntensityUnits', 'Candelas'), ('Intensity', 0), ('AttenuationRadius', 900), ('LightColor', '(R=255,G=196,B=120,A=255)')):
            t.do(f'set Light_{k}.PointLightComponent.{prop} {value}')
    t.settle(90)

    def step(i):
        q = smooth((i - 90) / 150)
        t.values['Number'] = dict(value=round(q, 3))
        for k in range(5):
            tune(t, f'Lamp_{k}', Glow=.05 + 12. * q)
            t.do(f'set Light_{k}.PointLightComponent.Intensity {22. * q:.4f}')
    run(t, 6., step)


def numbers(t):        # 7: pink (0-59), red out (60-119), green in (150-209), cyan (-299); 16, 17: pink (300-419), Param1 = 0: blue (420-539), 1 again: pink (540-659)
    stand(t, (-330., 420., 260.), (0., 0., 95.), 40.)
    cube(t)
    t.settle(60)
    run(t, 11., lambda i: tune(t, 'Cube', Color=paint(c.mixed(i))))


def who(t):            # 25: over the floor the cube moves (0-199) or the camera moves (200-399)
    eye, spot = (250., 1180., 360.), (250., 0., 60.)
    stand(t, eye, spot, 50.)
    cube(t)
    t.settle(60)
    run(t, 200 / 60, lambda i: t.put('Cube', loc=(700. - 4.5 * i, 0., 100.)))
    t.put('Cube', loc=(250., 0., 100.))
    shift = lambda i: 4.5 * i - 450.
    t.cam((eye[0] + shift(0), *eye[1:]), (spot[0] + shift(0), *spot[1:]), fov=50.).settle(8)
    run(t, 200 / 60, lambda i: t.cam((eye[0] + shift(i), *eye[1:]), (spot[0] + shift(i), *spot[1:]), fov=50.))


def three(t):          # 26: the same moment from three places (60 pictures each)
    stand(t, (-420., -520., 330.), (120., 0., 80.), 60.)
    cube(t)
    t.settle(60)
    for eye in ((-420., -520., 330.), (640., 560., 90.), (60., 380., 780.)):
        t.cam(eye, (120., 0., 80.), fov=60.).settle(6)
        run(t, 1., lambda i: show(t, 26.))


def body(t, f=0., use=()):
    """The camera as the editor draws it."""
    place = first(f, use)
    shape(t, 'CameraActor', BODY, place[0], rot=place[1], scale=(1.7,) * 3, Color=(.16, .18, .2), Roughness=.45)


def scene(t):          # 27-30: the camera at -500 and the cube; both rest (0-119), one round trip (120-319)
    stand(t, (-260., 1120., 560.), (-60., 0., 60.), 60.)
    cube(t)
    body(t)
    t.settle(60)
    run(t, 320 / 60, lambda i: show(t, c.frame(max(0, i - 120))))


def outside(t):        # 33-37: camera and cube from outside; keys for X (0-199), X and Y (200-399), X, Y and yaw (400-599)
    stand(t, (120., 1500., 900.), (0., 190., 0.), 52.)
    cube(t)
    body(t)
    t.settle(60)

    def step(i):
        f, use = c.frame(i), (('x',), ('x', 'y'), ('x', 'y', 'yaw'))[i // 200]
        show(t, f)
        place = first(f, use)
        t.put('CameraActor', loc=place[0], rot=place[1])
    run(t, 10., step)


def top(t):            # 36, 37: straight from above, X to the right and Y down; the camera looks ahead (0-119), turns by -45 degrees (120-179), rests (180-299)
    stand(t)
    cube(t, 50.)
    body(t, 50., ('x', 'y'))
    t.cam((250., 250., 1650.), turn=(-90., -90., 0.), fov=54.).settle(90)
    run(t, 5., lambda i: t.put('CameraActor', rot=(0., -45. * smooth((i - 120) / 60), 0.)))


def picture(use, rounds=2):
    """What CameraActor films when the channels in `use` have keys."""
    def film(t):
        stand(t)
        cube(t)
        shoot_from(t, first(0., use))
        t.settle(90)
        run(t, rounds * 200 / 60, lambda i: (show(t, c.frame(i)), shoot_from(t, first(c.frame(i), use))))
    return film


def second(t):         # 39: the second camera in the level, from outside (0-119); 39, 43: what it films during one round trip (120-319)
    stand(t, (250., 1700., 700.), (250., 0., 270.), 50.)
    cube(t, 50.)
    shape(t, 'CameraActor2', BODY, HIGH[0], rot=HIGH[1], scale=(1.7,) * 3, Color=(.16, .18, .2), Roughness=.45)
    t.settle(60)
    run(t, 2., lambda i: None)
    t.do('hide CameraActor2 1')
    show(t, 0.)
    shoot_from(t, HIGH)
    t.settle(30)
    run(t, 200 / 60, lambda i: show(t, c.frame(i)))


def cut(f, place=first):
    return HIGH if CUTS[0] <= f < CUTS[1] else place(f)


def result(with_ball):
    """1, 52, 55: the finished level: colour, moving camera, cuts; with or without the ball of the default pawn."""
    def film(t):
        stand(t)
        cube(t)
        if with_ball:
            ball(t)
        shoot_from(t, first(0.))
        t.settle(90)
        run(t, 400 / 60, lambda i: (show(t, c.frame(i)), shoot_from(t, cut(c.frame(i)))))
    return film


FLY = lambda i: (SEAT[0] - 120. + 520. * smooth((i - 60) / 150) - 520. * smooth((i - 250) / 100), SEAT[1], 100.)


def pawn(t):           # 45, 46: the ball waits (0-59), W: it flies forward (60-209), S: back (250-349)
    stand(t)
    cube(t)
    ball(t, FLY(0))
    shoot_from(t, first(0., ()))
    t.settle(90)
    run(t, 6., lambda i: t.put('DefaultPawn', loc=FLY(i)))


START, GOAL = (-560., 210., 130.), (330., 330., 230.)


def flight(inside):
    """47: one flight, seen through the eyes of the ball and from outside."""
    def film(t):
        stand(t, (-120., 1250., 420.), (-60., 80., 90.), 60.)
        cube(t)
        way = lambda i: mix(START, GOAL, smooth((i - 20) / 220))
        if not inside:
            ball(t, START)
        else:
            t.cam(START, (0., 0., 100.), fov=90.)
        t.settle(90)

        def step(i):
            p = way(i)
            if inside:
                t.cam(p, (0., 0., 100.), fov=90.)
            else:
                t.put('DefaultPawn', loc=p)
        run(t, 260 / 60, step)
    return film


def glitch(t):         # 53, 54: a wrong key: at the cut the cube is suddenly at 700
    stand(t)
    cube(t)
    shoot_from(t, first(0.))
    t.settle(90)

    def step(i):
        f = c.frame(i)
        show(t, f)
        t.put('Cube', loc=(c.wrong(f), 0., 100.))
        shoot_from(t, cut(f))
    run(t, 200 / 60, step)


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

def green(t):          # 25: three numbers: red and blue go out together
    stand(t)
    cube(t)
    t.settle(60)

    def step(i):
        f = c.frame(i)
        t.put('Cube', loc=(c.at(f), 0., 100.))
        tune(t, 'Cube', Color=paint((c.at(f, PARAMS[0]), c.at(f, PARAMS[1]), c.at(f, c.BLUE_TOO))))
    run(t, 400 / 60, step)


def effects(t):        # 26: the same rise and fall on the glow of a ball and on the opacity of a cube
    from surfaces import clear
    stand(t, (250., 960., 250.), (250., 0., 95.), 48.)
    clear(t)
    evening(t, 1.1, .7)
    shape(t, 'Lamp', BALL, (20., 0., 110.), scale=(1.5,) * 3, Color=(1., .5, .12), Roughness=.6, Glow=0.)
    t.do('set Lamp.StaticMeshComponent.CastShadow False', 'actor Light /Script/Engine.PointLight 20 60 110')
    for prop, value in (('IntensityUnits', 'Candelas'), ('Intensity', 0), ('AttenuationRadius', 1100), ('CastShadows', 'False'), ('LightColor', '(R=255,G=176,B=90,A=255)')):
        t.do(f'set Light.PointLightComponent.{prop} {value}')
    shape(t, 'Box', CUBE, (480., 0., 100.), (0., 24., 0.), scale=(1.5,) * 3, stuff='@Clear', Color=(.1, .6, .9), Opacity=1.)
    t.settle(90)

    def step(i):
        q = c.at(c.frame(i), ((0, 0.), (50, 1.), (100, 0.)))
        t.values['Number'] = dict(value=round(q, 3))
        tune(t, 'Lamp', Glow=9. * q)
        t.do(f'set Light.PointLightComponent.Intensity {30. * q:.4f}')
        tune(t, 'Box', Opacity=1. - q)
    run(t, 400 / 60, step)


NEAR_, FAR_ = ((2150., -20., 240.), (2330., 820., 170.)), ((1300., -2700., 1400.), (1420., 800., 130.))


def opening(t):        # 48, 49: the camera draws back over the land of 4.3, with Auto (0-359) and with linear keys (360-719)
    import ground as g
    from takes_4_3 import basin, site
    h = g.hills()
    site(t, eye=NEAR_[0], look=NEAR_[1], fov=58., stuff='Layered', h=h, painted=g.road(), sun=(-14., -120.))
    basin(t)
    t.settle(150)
    keys = ((0, 0.), (150, 1.))
    for part, how in enumerate(('auto', 'linear')):
        for i in range(360):
            q = c.at(max(0., min(150., (i - 30) / 2)), keys, how)
            eye, look = (mix(a, b, q) for a, b in zip(NEAR_, FAR_))
            t.values['Camera'] = dict(way=round(q, 4))
            t.cam(eye, look, fov=58.)
            if i == 0:
                t.settle(60)
            t.frame()


VIEWS = ((250., 1050., 330.), (250., 0., 70.), 58.), ((110., 540., 170.), (110., 0., 70.), 52.), ((250., 380., 820.), (250., 0., 60.), 58.)


def shots(t):          # 60: far (0-149), close (150-269), from above (270-399)
    stand(t, *VIEWS[0])
    cube(t)
    t.settle(60)

    def step(i):
        eye, look, fov = VIEWS[0 if i < 150 else 1 if i < 270 else 2]
        t.cam(eye, look, fov=fov)
        show(t, c.frame(i))
        if i in (150, 270):
            t.settle(20)
    run(t, 400 / 60, step)


NEW = {'5.2-green': green, '5.2-effects': effects, '5.2-opening': opening, '5.2-shots': shots}
TAKES = {'5.2-ball': result(True), '5.2-side': side(PARAMS), '5.2-early': side(EARLY), '5.2-lamps': lamps, '5.2-numbers': numbers, '5.2-who': who, '5.2-three': three, '5.2-scene': scene, '5.2-outside': outside,
         '5.2-top': top, '5.2-front': picture(()), '5.2-along': picture(('x',)), '5.2-aside': picture(('x', 'y')), '5.2-follow': picture(('x', 'y', 'yaw')), '5.2-second': second, '5.2-cut': result(False),
         '5.2-pawn': pawn, '5.2-inside': flight(True), '5.2-flight': flight(False), '5.2-glitch': glitch}

TAKES |= NEW
