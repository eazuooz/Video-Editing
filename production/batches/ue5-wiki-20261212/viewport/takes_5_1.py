"""Lesson 5.1: a cube goes five meters and comes back. All positions come from curves.py.

X runs to the right on the screen. One round trip has 100 frames of the sequence = 200 pictures of the film.
"""
import curves as c
from film import mix, smooth
from surfaces import shape, solid
from takes_1_2 import CUBE, linear, path
from takes_2_1 import BALL, bare

EYE, AIM = (250., 1180., 470.), (250., 0., 70.)
PINK, GOLD, BLUE, GREEN, WHITE = (.9, .07, .55), (1., .5, .05), (.03, .33, .85), (.08, .55, .2), (.9, .9, .9)
PROPS = '/Game/StarterContent/Props/'


def stand(t, eye=EYE, look=AIM, fov=50.):
    solid(t)
    bare(t, eye, look, fov=fov)
    return t.do('rot DirectionalLight -42 -55 0')


def cube(t, name='Cube', loc=(0., 0., 100.), color=PINK, scale=(1., 1., 1.), mesh=CUBE, **more):
    return shape(t, name, mesh, loc, scale=scale, Color=color, Roughness=.5, **more)


def run(t, seconds, step):
    """step(i) sets the state of picture i."""
    for i in range(round(seconds * 60)):
        step(i)
        t.frame()


def two(t):            # 1, 5, 28, 49: linear in front, auto behind
    stand(t)
    cube(t, 'Linear', (0., 160., 100.), GOLD)
    cube(t, 'Auto', (0., -160., 100.), BLUE)
    t.settle(60)
    run(t, 800 / 60, lambda i: (t.put('Linear', loc=(c.at(c.frame(i), how='linear'), 160., 100.)), t.put('Auto', loc=(c.at(c.frame(i)), -160., 100.))))


def places(t):         # 3, 8, 11, 36: X is 0 (0-89), 500 (90-239), 0 again
    stand(t)
    cube(t)
    t.do('select Cube', 'gizmo move').settle(60).hold(1.5)
    t.put('Cube', loc=(500., 0., 100.)).settle(4).hold(2.5)
    t.put('Cube', loc=(0., 0., 100.)).settle(4).hold(2.)


def resting(t):        # 3, 13, 22, 36: nothing is selected, nothing moves
    stand(t)
    cube(t)
    t.settle(60).hold(2.)


def low(t):            # 8: on the floor the corners sink in (0-179), one meter up they don't (180-359)
    stand(t, (640., 230., 150.), (0., 0., 70.), 45.)
    cube(t, loc=(0., 0., 50.))
    t.settle(60)
    run(t, 3., lambda i: t.put('Cube', loc=(0., 0., 50.), rot=(0., 0., 90. * smooth(min(1., i / 150)))))
    run(t, 3., lambda i: t.put('Cube', loc=(0., 0., 100.), rot=(0., 0., 90. * smooth(min(1., i / 150)))))


def near(t):           # 10: F brings the view to the cube (0-89); too near, the cube leaves the view (90-239); the camera steps back (240-359); it comes back in full view (360-509)
    close, spot = (60., 380., 190.), (0., 0., 95.)
    stand(t)
    cube(t)
    t.do('select Cube').settle(60).hold(.5)
    path(t, EYE, close, .5, AIM, spot)
    t.hold(.5)
    t.do('select -')
    run(t, 2.5, lambda i: t.put('Cube', loc=(c.at(max(0, min(50, (i - 40) / 2)), how='auto'), 0., 100.)))
    path(t, close, EYE, 2., spot, AIM)
    run(t, 2.5, lambda i: t.put('Cube', loc=(c.at(50 + min(50, i / 2)), 0., 100.)))


def one(t):            # 23-30: auto twice (0-399), linear twice (400-799)
    stand(t)
    cube(t)
    t.settle(60)
    run(t, 800 / 60, lambda i: t.put('Cube', loc=(c.at(c.frame(i), how='auto' if i < 400 else 'linear'), 0., 100.)))


def marks(t):          # 31: a mark every five frames on the way out
    stand(t, (250., 1080., 640.), (250., 0., 20.))
    lanes = (('Linear', 190., GOLD, 'linear'), ('Auto', -150., BLUE, 'auto'))
    for name, y, color, how in lanes:
        cube(t, name, (0., y, 100.), color)
        for k in range(11):
            cube(t, f'{name}_{k}', (c.at(5 * k, how=how), y + 95., -60.), color, (.2, .2, .2), BALL)
    t.settle(60)

    def step(i):
        for name, y, color, how in lanes:
            t.put(name, loc=(c.at(min(50., i / 2), how=how), y, 100.))
            if i <= 100 and i % 10 == 0:
                t.put(f'{name}_{i // 10}', loc=(c.at(i / 2, how=how), y + 95., 12.))
    run(t, 500 / 60, step)


def steep(t):          # 33: the handles of the first and the last key are raised
    stand(t)
    cube(t)
    t.settle(60)
    run(t, 400 / 60, lambda i: t.put('Cube', loc=(c.at(c.frame(i), how=c.STEEP), 0., 100.)))


def over(t):           # 34: past the turning point and back
    stand(t)
    cube(t)
    cube(t, 'Limit', (552., 0., 1.), (1., .03, .02), (.05, 2.4, .03))
    t.settle(60)
    run(t, 400 / 60, lambda i: t.put('Cube', loc=(c.at(c.frame(i), how=c.OVER), 0., 100.)))


def rate(t):           # 39: Play Rate 1 in front, 2 behind; both turn at the same line
    stand(t)
    cube(t, 'One', (0., 160., 100.), PINK)
    cube(t, 'Two', (0., -160., 100.), GREEN)
    for name, y in (('Limit_1', 160.), ('Limit_2', -160.)):
        cube(t, name, (552., y, 1.), (1., .03, .02), (.05, 1.8, .03))
    t.settle(60)
    run(t, 800 / 60, lambda i: (t.put('One', loc=(c.at(c.frame(i)), 160., 100.)), t.put('Two', loc=(c.at(c.frame(i, 2.)), -160., 100.))))


def steps(t):          # 40: three platforms with different start offsets
    stand(t, (-1050., 760., 560.), (0., -30., 40.), 48.)
    for name, y in (('Start', 560.), ('Goal', -560.)):
        cube(t, name, (0., y, 40.), WHITE, (3., 2., .8))
    for k, color in enumerate((GOLD, PINK, BLUE)):
        cube(t, f'Step_{k}', (0., 290. - 290. * k, 70.), color, (1.6, 1.6, .2))
    t.settle(60)
    run(t, 10., lambda i: [t.put(f'Step_{k}', loc=(c.at(c.frame(i, offset=33.3 * k)) * .8 - 200., 290. - 290. * k, 70.)) for k in range(3)])


def door(t):           # 41: opens once and stays open
    stand(t, (430., 330., 190.), (0., 20., 105.), 50.)
    t.do(f'mesh Frame {PROPS}SM_DoorFrame.SM_DoorFrame 0 0 0').put('Frame', (0., 0., 0.))
    t.do(f'mesh Door {PROPS}SM_Door.SM_Door 0 0 0').put('Door', (0., 45., 0.))      # its pivot is the hinge
    t.settle(60)
    run(t, 5., lambda i: t.put('Door', rot=(0., -100. * smooth(min(1., max(0., (i - 50) / 100))), 0.)))


def marked(t, scale=(1., 1., 1.)):
    cube(t, scale=scale)
    cube(t, 'Mark', (0., 0., 151.), WHITE, (.62 * scale[0], .62 * scale[1], .03))
    t.do('attach Mark Cube')


def spin(t):           # 42-45: Roll (0-399), Roll and Pitch (400-799)
    stand(t, (250., 1080., 420.), (250., 0., 95.))
    marked(t)
    t.settle(60)
    run(t, 800 / 60, lambda i: t.put('Cube', loc=(c.at(c.frame(i)), 0., 100.), rot=(1.8 * c.frame(i) if i >= 400 else 0., 0., 1.8 * c.frame(i))))


def long(t):           # 45: one and a half times as long in Y
    stand(t, (250., 1080., 420.), (250., 0., 95.))
    marked(t, (1., 1.5, 1.))
    t.settle(60)
    run(t, 400 / 60, lambda i: t.put('Cube', loc=(c.at(c.frame(i)), 0., 100.), rot=(1.8 * c.frame(i), 0., 1.8 * c.frame(i))))


def crash(t):          # 47, 48: slow, faster, then the wall
    stand(t)
    cube(t)
    cube(t, 'Wall', (580., 0., 150.), WHITE, (.6, 3., 3.))
    t.settle(60)
    run(t, 400 / 60, lambda i: t.put('Cube', loc=(c.at(min(50., (i % 200) / 2), c.CRASH, c.CRASHING), 0., 100.)))


def riddle(t):         # 50: only the sky behind it. The cube moves (0-299), the camera moves (300-599); both look the same
    eye, spot = (250., 1100., 120.), (250., 0., 330.)
    stand(t, eye, spot, 44.)
    way = lambda i: 370. - 740. * i / 299
    cube(t, loc=(250. + way(0), 0., 330.))
    t.settle(60)
    run(t, 5., lambda i: t.put('Cube', loc=(250. + way(i), 0., 330.)))
    t.put('Cube', loc=(250., 0., 330.))
    shift = lambda i: -way(i)
    t.cam((eye[0] + shift(0), *eye[1:]), (spot[0] + shift(0), *spot[1:]), fov=44.).settle(6)
    run(t, 5., lambda i: t.cam((eye[0] + shift(i), *eye[1:]), (spot[0] + shift(i), *spot[1:]), fov=44.))


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

def late(t):           # 36: the middle key at 75: slowly there, three times as fast back
    stand(t)
    cube(t)
    t.settle(60)
    run(t, 400 / 60, lambda i: t.put('Cube', loc=(c.at(c.frame(i), c.LATE, 'linear'), 0., 100.)))


def ball(t):           # 48, 49: up and down (0-399); pressed flat before and after the jump (400-799)
    stand(t, (250., 960., 330.), (250., 0., 165.), 46.)
    cube(t, 'Ball', (250., 0., 50.), GOLD, mesh=BALL)
    t.settle(60)

    def step(i):
        z, k = (c.at(c.frame(i), c.RISE), 1.) if i < 400 else c.bounce(c.frame(i))
        t.put('Ball', loc=(250., 0., z), scale=(k ** -.5, k ** -.5, k))
    run(t, 800 / 60, step)


def pair(t):           # 50: one playhead, two things
    stand(t)
    cube(t, 'Cube', (0., -190., 100.))
    cube(t, 'Ball', (250., 170., 50.), GOLD, mesh=BALL)
    t.settle(60)

    def step(i):
        z, k = c.bounce(c.frame(i))
        t.put('Cube', loc=(c.at(c.frame(i)), -190., 100.))
        t.put('Ball', loc=(250., 170., z), scale=(k ** -.5, k ** -.5, k))
    run(t, 400 / 60, step)


def uses(t):           # 51: a platform between two ledges, a coin, an elevator
    stand(t, (110., 1500., 560.), (110., 0., 130.), 61.)
    for name, x in (('Ledge_1', -520.), ('Ledge_2', 20.)):
        cube(t, name, (x, 0., 40.), WHITE, (2., 2., .8))
    cube(t, 'Step', (-340., 0., 70.), PINK, (1.6, 1.6, .2))
    t.do('mesh Coin /Engine/BasicShapes/Cylinder.Cylinder 270 0 130 0 0 90 .95 .95 .1', 'mat Coin 0 /Game/StarterContent/Materials/M_Metal_Gold.M_Metal_Gold')
    cube(t, 'Upper', (740., 0., 150.), WHITE, (2., 2., 3.))
    cube(t, 'Lift', (550., 0., 10.), BLUE, (1.6, 1.6, .2))
    t.settle(60)

    def step(i):
        f = i / 2
        t.put('Step', loc=(-340. + .36 * c.at(f % 100), 0., 70.))
        t.put('Coin', loc=(270., 0., 130.), rot=(0., 3.6 * f % 360, 90.))
        t.put('Lift', loc=(550., 0., 10. + 280. / 300. * c.at(f % 180, c.LIFT, 'linear')))
    run(t, 12., step)


def elevator(t):       # 56: waits, goes up, waits, comes down, with somebody on it
    from takes_5_3 import UP, act, person, place
    stand(t, (330., 1150., 430.), (40., 0., 212.), 59.)
    t.do('cmd r.TSR.ShadingRejection.Flickering 0')
    cube(t, 'Upper', (210., 0., 150.), WHITE, (2.4, 2.4, 3.))
    cube(t, 'Lift', (0., 0., 10.), BLUE, (1.7, 1.7, .2))
    person(t, x=0.)

    def step(i):
        z = c.at(c.frame(i, length=180), c.LIFT, 'linear') * 280. / 300.
        t.put('Lift', loc=(0., 0., 10. + z))
        act(t, 'idle', i / 60)
        place(t, 0., up=UP + 20. + z)
    step(0)
    t.settle(60)
    run(t, 720 / 60, step)


NEW = {'5.1-late': late, '5.1-ball': ball, '5.1-pair': pair, '5.1-uses': uses, '5.1-elevator': elevator}
TAKES = {'5.1-two': two, '5.1-x': places, '5.1-rest': resting, '5.1-low': low, '5.1-near': near, '5.1-one': one, '5.1-marks': marks, '5.1-steep': steep, '5.1-over': over, '5.1-rate': rate,
         '5.1-steps': steps, '5.1-door': door, '5.1-spin': spin, '5.1-long': long, '5.1-wall': crash, '5.1-riddle': riddle}

TAKES |= NEW
