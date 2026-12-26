"""Lesson 7.2: pushed balls. X runs to the right. The motions are worked out here from the numbers of the lesson.

Ball: a meter across, 109.456 kg (what the details panel shows). It rolls, so a push of F moves it by 5/7 F / mass.
Add Force counts in kg cm / s^2, so the difference of two locations in cm times a number can be put in directly.
"""
import math

from film import mix, smooth
from gait import FIT, TURN
from surfaces import shape
from takes_1_2 import CUBE
from takes_2_1 import BALL, TUBE
from takes_5_1 import BLUE, GOLD, WHITE, cube, run
from takes_5_3 import act, line, person, place, stand

RED, SAND = (.75, .03, .02), (.95, .75, .4)
G, MASS, R, BODY = 980., 109.456, 50., 34.
REACH = R + BODY                     # ball and capsule touch at this distance


def ball(t, name, y=0., color=RED):
    shape(t, name, BALL, (0., y, -300.), Color=color, Roughness=.45)
    shape(t, name + '_band', TUBE, (0., y, -300.), scale=(1.008, 1.008, .12), Color=WHITE, Roughness=.5)


def roll(t, name, x, y=0., z=R, turned=None):
    """turned: distance rolled, if it differs from x."""
    pitch = -math.degrees((x if turned is None else turned) / R)
    for part in (name, name + '_band'):
        t.put(part, (x, y, z), (pitch, 0., 0.))


def fall(s, high, bounce=.45, floor=R):
    """Height of the middle, s seconds after it was let go."""
    if s <= 0:
        return high
    d = math.sqrt(2 * (high - floor) / G)
    if s < d:
        return high - G * s * s / 2
    s, v = s - d, G * d * bounce
    while v > 25:
        if s < 2 * v / G:
            return floor + v * s - G * s * s / 2
        s, v = s - 2 * v / G, v * bounce
    return floor


def coast(s, v, slow=.9):
    """Way of a ball that rolls on and gets slower."""
    return v / slow * (1 - math.exp(-slow * max(0., s)))


def two(t):            # 3: the written motion alone (0-239), physics alone (240-479), both (480-779)
    stand(t, (180., 1230., 560.), (180., 0., 60.), 59.)
    for y in (-190., 190.):
        cube(t, f'Wall_{"a" if y < 0 else "p"}', (330., y, 80.), WHITE, (.3, 2., 1.6))
    ball(t, 'Anim', -190., BLUE)
    ball(t, 'Phys', 190., RED)
    v, first, hit = 330., -330., 330. - 15. - R

    def anim(s):
        x = first + min(1040., v * max(0., s))
        roll(t, 'Anim', x, -190.)

    def phys(s):
        way = v * max(0., s)
        x = first + way if first + way < hit else hit - coast(s - (hit - first) / v, v * .55)
        roll(t, 'Phys', x, 190.)

    def step(i):
        s = i / 60
        if i < 240:
            anim(s - .4), phys(0.)
        elif i < 480:
            anim(9.), phys(s - 4.4)
        else:
            anim(s - 8.4), phys(s - 8.4)
    step(0)
    t.settle(60)
    run(t, 13., step)


def laws(t):           # 4: let go (0-179), bumped (180-419), rolls on (420-779)
    stand(t, (120., 1150., 330.), (120., 0., 130.), 52.)
    for name, color in (('One', RED), ('Two', BLUE)):
        ball(t, name, 0., color)
    cube(t, 'Hand', (0., 0., -400.), GOLD, (.3, 1., 1.))

    def step(i):
        s = i / 60
        hand = -900.
        if i < 180:
            roll(t, 'One', 120., z=fall(s - .6, 330.), turned=0.)
            roll(t, 'Two', 5000.)
        elif i < 420:
            s -= 3.
            meet, v = 1.1, 300.
            before = v * min(s, meet)
            after = coast(s - meet, 210.)
            roll(t, 'One', 120. - R - v * meet + before - after)
            roll(t, 'Two', 120. + R + v * meet - before + after)
        else:
            s -= 7.
            push, a = 1.2, 300.
            q = min(s, push)
            x = -330. + a * q * q / 2
            hand = x - R - 15. if s < push else -330. + a * push * push / 2 - R - 15.
            roll(t, 'One', x + (coast(s - push, a * push, .5) if s > push else 0.))
            roll(t, 'Two', 5000.)
        t.put('Hand', loc=(hand, 0., 50.))
    step(0)
    t.settle(60)
    run(t, 13., step)


def shell(t):          # 11: both wait (0-59), fall; the left one goes through the floor
    stand(t, (0., 1000., 330.), (0., 0., 150.), 50.)
    ball(t, 'Bare', 0., BLUE)
    ball(t, 'Shell', 0., RED)

    def step(i):
        s = i / 60 - 1.
        roll(t, 'Bare', -190., z=max(-400., 330. - G * max(0., s) ** 2 / 2), turned=0.)
        roll(t, 'Shell', 190., z=fall(s, 330.), turned=0.)
    step(0)
    t.settle(60)
    run(t, 6., step)


def bump(t):           # 14: walks up to the ball, the ball rolls away
    stand(t, (190., 1150., 300.), (190., 0., 100.), 50.)
    person(t)
    ball(t, 'Sphere', 0., RED)
    v = FIT / 4
    start = -4 * v / 2 - REACH - 60.
    touch = (0. - REACH - start) / v

    def step(i):
        s = i / 60 - .6
        walked = max(0., min(touch + .8, s))
        x = start + v * walked
        place(t, x)
        act(t, *(('walk', walked) if 0 < walked < touch + .8 else ('idle', max(0., s))))
        roll(t, 'Sphere', coast(s - touch, v * 1.7, .5))
    step(0)
    t.settle(60)
    run(t, 8., step)


def push(t):           # 15: put down again and again (0-239), pushed for 1.5 seconds and left alone (240-719)
    stand(t, (180., 1230., 520.), (180., 0., 60.), 59.)
    ball(t, 'Moved', -170., BLUE)
    ball(t, 'Pushed', 170., RED)
    first, a, on = -330., 230., 1.5

    def way(s):
        q = max(0., min(s, on))
        return a * q * q / 2 + (coast(s - on, a * on, .62) if s > on else 0.)

    def step(i):
        roll(t, 'Moved', first + 260. * (min(4, i // 48) if i < 240 else 4), -170., turned=0.)
        roll(t, 'Pushed', first + (way(i / 60 - 4.5) if i >= 240 else 0.), 170.)
        t.values['Pushed']['on'] = 0 < i / 60 - 4.5 < on
    step(0)
    t.settle(60)
    run(t, 12., step)


def times(t):          # 21: the three balls start together
    stand(t, (430., 1330., 760.), (470., 0., 40.), 56.)
    lanes = (('One', -260., 1., BLUE, 'Body'), ('Ten', 0., 10., GOLD, 'Body1'), ('Hundred', 260., 100., RED, 'Body2'))
    for name, y, _, color, who in lanes:
        ball(t, name, y, color)
        person(t, who, 1000., y)
    states = {name: [0., 0.] for name, *_ in lanes}

    def step(i):
        for name, y, k, _, who in lanes:
            x, v = states[name]
            place(t, 1000., turn=TURN + 180., name=who, y=y)
            act(t, 'idle', i / 60 + y / 300. + 2., who)
            roll(t, name, x, y)
            if i:
                for _ in range(8):
                    v += (k * (1000. - x) * 5 / 7 / MASS - .01 * v) / 480
                    x += v / 480
                if x > 1000. - REACH:
                    x, v = 1000. - REACH, 0.
                states[name] = [x, v]
    step(0)
    t.settle(60)
    run(t, 7.5, step)


def flee(t):           # 32: the subtraction the other way round: walks after a ball that runs away
    stand(t, (300., 1330., 420.), (300., 0., 90.), 61.)
    person(t)
    ball(t, 'Sphere', 0., RED)
    v, state = FIT / 4, [100., 0.]

    def step(i):
        s = max(0., min(3.6, i / 60 - .5))
        me = -330. + v * s
        place(t, me)
        act(t, *(('walk', s) if 0 < s < 3.6 else ('idle', i / 60)))
        x, u = state
        roll(t, 'Sphere', x)
        if s > 0:
            for _ in range(8):
                u += (50. * (x - me) * 5 / 7 / MASS - .01 * u) / 480
                x += u / 480
            state[:] = [x, u]
    step(0)
    t.settle(60)
    run(t, 5.5, step)


TAKES = {'7.2-two': two, '7.2-laws': laws, '7.2-shell': shell, '7.2-bump': bump, '7.2-push': push, '7.2-times': times, '7.2-flee': flee}
