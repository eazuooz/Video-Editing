"""Lesson 5.3: a character is stood on the floor, given a motion, and sent forward.

The body is the practice character of the engine. X runs to the right. A character has two places: its own (middle of the capsule,
`Character` in the values) and the one of its mesh relative to that (`Mesh`); the body on the picture stands at the sum of both.
Poses come from the two animation files of the engine at the time of the timetable: 0-60 standing, 60-180 walking, 30 frames a second.
Times, distances and places of the bones are in gait.py.
"""
import math

from film import mix, smooth
from gait import DOWN, FIT, LONG, TURN, UP, WAY, ahead, arm_turns, eased, length, timetable
from surfaces import shape
from takes_1_2 import CUBE
from takes_5_1 import WHITE, run
from takes_5_1 import stand as floor

HOME = '/Engine/Tutorial/SubEditors/TutorialAssets/Character/'
BODY, WALK, IDLE = (HOME + f'{n}.{n}' for n in ('TutorialTPP', 'Tutorial_Walk_Fwd', 'Tutorial_Idle'))
CLIPS = dict(walk=WALK, idle=IDLE)


def stand(t, *a, **more):
    """The floor. The flicker test of the temporal smoothing takes fast limbs for flicker and leaves an orange smear behind them."""
    floor(t, *a, **more)
    return t.do('cmd r.TSR.ShadingRejection.Flickering 0')


def line(t, x=0., wide=2.4):
    """The start line on the floor."""
    shape(t, f'Line_{round(x)}', CUBE, (x, 0., .6), scale=(.07, wide, .012), Color=WHITE, Roughness=.7)


def person(t, name='Body', x=0., y=0.):
    t.do(f'body new {name} {BODY} {x:.2f} {y:.2f} 0 0 {TURN} 0')
    place(t, x, name=name, y=y)


def place(t, x=0., up=UP, down=DOWN, turn=TURN, name='Body', y=0.):
    """Character at (x, y, up), its mesh `down` below it and turned."""
    who = '' if name == 'Body' else name.removeprefix('Body')
    t.values['Character' + who] = dict(loc=(x, y, up), rot=(0., 0., 0.), scale=(1., 1., 1.))
    t.values['Mesh' + who] = dict(loc=(0., 0., down), rot=(0., turn, 0.), scale=(1., 1., 1.))
    t.put(name, (x, y, up + down), (0., turn, 0.))


def act(t, clip, seconds, name='Body', loop=True):
    n = length(clip)
    at = seconds % n if loop else min(seconds, n)
    t.do(f'body pose {name} {CLIPS[clip]} {at:.4f}')
    t.values.setdefault(name, {})['pose'] = (clip, round(at, 4))


SIDE = (70., 640., 150.), (0., 0., 86.), 44.


def spot(t):           # 1, 27, 28, 51, end of 5.2: walking on the start line, a step every .46 seconds
    stand(t, *SIDE)
    line(t)
    person(t)
    act(t, 'walk', 0.)
    t.settle(60)
    run(t, 10., lambda i: act(t, 'walk', i / 60))


def slide(t):          # 3, 7: only the location moves
    stand(t, (40., 800., 190.), (0., 0., 88.), 44.)
    line(t, -190.)
    person(t, x=-190.)
    t.settle(60)
    run(t, 5., lambda i: place(t, mix(-190., 190., smooth((i - 30) / 240))))


def inside(t):         # 4, 7: walking, seen a little from the front, for the bones to be drawn over it
    stand(t, (360., 500., 150.), (0., 0., 90.), 40.)
    person(t)
    act(t, 'walk', 0.)
    t.settle(60)
    run(t, 8., lambda i: act(t, 'walk', i / 60))


def elbow(t):          # 5: the bones of the arm turned one by one
    stand(t, (430., -70., 178.), (0., -62., 147.), 40.)
    t.do(f'body doll Body {BODY} 0 0 0 0 {TURN} 0')
    t.put('Body', (0., 0., 0.), (0., TURN, 0.))
    t.settle(60)

    def step(i):
        e, s = arm_turns(i)
        t.do(f'body turn Body upperarm_l {s:.3f} 0 0', f'body turn Body lowerarm_l {e:.3f} 0 0')
        t.values['Body'].update(elbow=round(e, 1), shoulder=round(s, 1))
    run(t, 8., step)


def slow(t):           # 6, 26: one round of the file at a quarter of its speed, exactly from the side
    stand(t, (0., 640., 96.), (0., 0., 88.), 40.)
    line(t)
    person(t)
    act(t, 'walk', 0.)
    t.settle(60)
    run(t, 10., lambda i: act(t, 'walk', i / 240))


def empty(t):          # 9, 10: a floor, a wall, and a capsule that nobody sees in the picture itself; the lesson draws it
    stand(t, (-300., 700., 250.), (50., 0., 108.), 47.)
    shape(t, 'Wall', CUBE, (215., 0., 110.), scale=(.3, 3.4, 2.2), Color=(.1, .2, .34), Roughness=.7)
    t.values['Character'] = dict(loc=(-90., 0., 88.), rot=(0., 0., 0.), scale=(1., 1., 1.))
    t.settle(60)

    def step(i):          # falls on the floor (30-75), runs into the wall (110-220)
        drop, go = min(1., max(0., (i - 30) / 40)) ** 2, max(0., min(1., (i - 110) / 100))
        t.values['Character']['loc'] = (mix(-90., 200. - 34., go), 0., mix(150., 88., drop))
    run(t, 6., step)


def put(t):            # 15-20: 0-119 as placed; 120-179 Character to 90; 300-359 Mesh to -90; 480-539 Mesh turned
    stand(t, (470., 760., 215.), (0., 0., 150.), 46.)
    person(t)
    place(t, up=128., down=0., turn=0.)
    t.settle(60)
    run(t, 11., lambda i: place(t, up=mix(128., UP, smooth((i - 120) / 60)), down=mix(0., DOWN, smooth((i - 300) / 60)), turn=mix(0., TURN, smooth((i - 480) / 60))))


def minus(t):          # 19: left -90, right without the minus sign
    stand(t, (330., 1080., 230.), (0., 0., 174.), 45.)
    person(t, 'BodyA', -150.)
    person(t, 'BodyB', 150.)
    for who in 'AB':
        place(t, -150. if who == 'A' else 150., down=0., name='Body' + who)
    t.settle(60)

    def step(i):
        q = smooth((i - 40) / 60)
        place(t, -150., down=-90. * q, name='BodyA')
        place(t, 150., down=90. * q, name='BodyB')
    run(t, 5., step)


def rest(t):           # 2, 14, 21: it stands with its arms spread
    stand(t, (430., 560., 190.), (0., 0., 90.), 40.)
    person(t)
    t.settle(60)

    def step(i):
        a = math.radians(mix(52., 34., smooth(i / 299)))
        t.cam((706. * math.cos(a), 706. * math.sin(a), 190.), (0., 0., 90.))
    run(t, 5., step)


def loops(t):          # 25: left with Looping, right without
    stand(t, (430., 560., 170.), (0., 0., 88.), 44.)
    person(t, 'BodyA', -85.)
    person(t, 'BodyB', 85., -40.)
    for who in 'AB':
        act(t, 'walk', 0., 'Body' + who)
    t.settle(60)

    def step(i):
        act(t, 'walk', i / 60, 'BodyA')
        act(t, 'walk', i / 60, 'BodyB', loop=False)
    run(t, 7., step)


def wait(t):           # 29, 35, 38, 40, 41: two rounds of the timetable, still on the spot
    stand(t, *SIDE)
    line(t)
    person(t)
    act(t, 'idle', 0.)
    t.settle(60)
    run(t, 12., lambda i: act(t, *timetable(i / 2)))


WIDE = (200., 850., 200.), (200., 0., 92.), 44.
FAR = (FIT / 2, 1190., 250.), (FIT / 2, 0., 110.), 44.


def going(way=WAY, start=60., ease=False):
    """42-45: the timetable with keys on location X; 2, 51, 52: with the distance that fits the steps."""
    def film(t):
        stand(t, *(WIDE if way == WAY else FAR))
        line(t)
        person(t)
        act(t, 'idle', 0.)
        t.settle(60)

        def step(i):
            f = i / 2 % 180
            place(t, (eased if ease else ahead)(f, way, start))
            act(t, *timetable(f))
        run(t, 12. if start == 60. and not ease else 6., step)
    return film


def feet(way):
    """46-48: four seconds of walking with the camera beside it; way = distance in these four seconds."""
    def film(t):
        stand(t, (0., 420., 62.), (0., 0., 42.), 40.)
        for n in range(-3, 15):
            line(t, 100. * n, 2.)
        person(t)
        act(t, 'walk', 0.)
        t.settle(60)

        def step(i):
            x = way / 4 * i / 60
            t.cam((x, 420., 62.), (x, 0., 42.))
            place(t, x)
            act(t, 'walk', i / 60)
        run(t, 5., step)
    return film


def sunk(t):           # 49, 50: Mesh at -112: feet in the floor; 150-209 Character raised, 270-299 back, 330-389 Mesh raised
    stand(t, (300., 480., 115.), (0., 0., 84.), 48.)
    person(t)
    place(t, down=-112.)
    act(t, 'walk', .1)
    t.settle(60)

    def step(i):
        lift = 22. * (smooth((i - 150) / 60) - smooth((i - 270) / 30))
        place(t, up=UP + lift, down=mix(-112., DOWN, smooth((i - 330) / 60)))
    run(t, 8., step)


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

def slower(t):         # 51: four seconds of walking, behind at full speed, in front at half speed with half the distance
    stand(t, (FIT / 2, 1230., 330.), (FIT / 2, 0., 90.), 44.)
    for x in (0., FIT / 2, FIT):
        line(t, x, 4.)
    person(t, 'Body', 0., -130.)
    person(t, 'Body1', 0., 130.)
    for name in ('Body', 'Body1'):
        act(t, 'walk', 0., name)
    t.settle(60)

    def step(i):
        s = min(4., i / 60)
        for name, y, rate in (('Body', -130., 1.), ('Body1', 130., .5)):
            place(t, FIT / 4 * s * rate, name=name, y=y)
            act(t, 'walk', s * rate, name)
    run(t, 5., step)


def meeting(t):        # 52: somebody waits; the other one walks up and stops in front (0-359); the camera comes closer
    stand(t, (0., 900., 210.), (0., 0., 100.), 44.)
    line(t, -75.)
    person(t, 'Body', -75. - FIT / 2, 0.)
    person(t, 'Body1', 90., 0.)
    act(t, 'idle', 0.)
    act(t, 'idle', 1.1, 'Body1')
    t.settle(60)

    def step(i):
        s = i / 60
        walked = max(0., min(2., s - 1.))
        place(t, -75. - FIT / 2 + FIT / 4 * walked - (60. if walked <= 0 else 0.))
        act(t, *(('walk', walked) if 0 < walked < 2. else ('idle', s)))
        place(t, 90., turn=TURN + 180., name='Body1')
        act(t, 'idle', 1.1 + s, 'Body1')
        q = smooth((i - 170) / 130)
        t.cam((mix(0., 5., q), mix(900., 520., q), mix(210., 165., q)), (mix(-60., 5., q), 0., mix(100., 112., q)), fov=44.)
    step(0)
    t.settle(60)
    run(t, 7., step)


def three_bars(t):     # 55: two seconds standing, two walking, two standing
    stand(t, (FIT / 4, 830., 210.), (FIT / 4, 0., 95.), 44.)
    line(t)
    line(t, FIT / 2)
    person(t)
    act(t, 'idle', 0.)
    t.settle(60)

    def step(i):
        s = i / 60 % 6
        walked = max(0., min(2., s - 2.))
        place(t, FIT / 4 * walked)
        act(t, *(('walk', walked) if 0 < walked < 2. else ('idle', s)))
    run(t, 12., step)


NEW = {'5.3-half': slower, '5.3-meet': meeting, '5.3-home': three_bars}
TAKES = {'5.3-spot': spot, '5.3-slide': slide, '5.3-inside': inside, '5.3-elbow': elbow, '5.3-slow': slow, '5.3-empty': empty, '5.3-put': put, '5.3-minus': minus,
         '5.3-rest': rest, '5.3-loop': loops, '5.3-wait': wait, '5.3-forward': going(), '5.3-walk': going(FIT), '5.3-early': going(start=0.), '5.3-ease': going(ease=True),
         '5.3-fit': feet(FIT), '5.3-short': feet(WAY), '5.3-long': feet(LONG), '5.3-sunk': sunk}

TAKES |= NEW
