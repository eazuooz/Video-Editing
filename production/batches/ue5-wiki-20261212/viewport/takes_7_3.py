"""Lesson 7.3: things that happen at a touch. X runs to the right; the person, the balls and their speeds are those of 7.2."""
import math

from film import mix, smooth
from gait import FIT, TURN
from surfaces import shape
from takes_2_1 import TUBE
from takes_5_1 import BLUE, GOLD, GREEN, WHITE, cube, run
from takes_5_3 import act, person, place, stand
from takes_7_2 import BODY, G, MASS, R, REACH, RED, ball, roll

V, AWAY = FIT / 4, -500.


def gone(x, y=0.):
    return (x, y, AWAY)


def uses(t):           # 3: a coin (0-239), a door that opens (240-479), a ball that hits (480-719)
    stand(t, (60., 1150., 260.), (60., 0., 118.), 50.)
    person(t)
    shape(t, 'Coin', TUBE, gone(60.), (0., 0., 90.), (.8, .8, .09), Color=(1., .62, .08), Metallic=1., Roughness=.3)
    for name, y in (('Post_1', -95.), ('Post_2', 95.)):
        cube(t, name, gone(60., y), WHITE, (.3, .3, 2.6))
    cube(t, 'Slab', gone(60.), BLUE, (.14, 1.6, 2.3))
    shape(t, 'Shot', '/Engine/BasicShapes/Sphere.Sphere', gone(0.), scale=(.5, .5, .5), Color=RED, Roughness=.45)

    def step(i):
        s, part = (i % 240) / 60, i // 240
        t.put('Coin', loc=gone(60.)), t.put('Slab', loc=gone(60.)), t.put('Shot', loc=gone(0.))
        for name, y in (('Post_1', -95.), ('Post_2', 95.)):
            t.put(name, loc=(60., y, 130.) if part == 1 else gone(60., y))
        t.cam(*(((60., 1150., 260.), (60., 0., 118.)) if part != 1 else ((760., 860., 330.), (50., 0., 135.))), fov=50.)
        if part < 2:
            walked = max(0., min(3., s - .4))
            x = -200. + V * walked
            place(t, x)
            act(t, *(('walk', walked) if 0 < walked < 3. else ('idle', s)))
        if part == 0:
            taken = x > 60. - BODY - 20.
            t.put('Coin', loc=gone(60.) if taken else (60., 0., 112.), rot=(0., 150. * s % 360, 90.))
            t.values['Coin']['taken'] = taken
        elif part == 1:
            up = smooth(max(0., min(1., (x + 130.) / 90.)))
            t.put('Slab', loc=(60., 0., 115. + 250. * up))
            t.values['Slab']['open'] = up > .5
        else:
            place(t, 170.)
            act(t, 'idle', s)
            meet, end, high = 1.2, 170. - BODY - 25., 125.
            if s < meet:                       # thrown so that it meets the body on its way down
                q = s / meet
                x, z = mix(-520., end, q), 60. + (high - 60.) * q + 300. * q * (1 - q)
            else:
                d = s - meet
                x, z = end - 110. * d, max(25., high - G * d * d / 2)
            t.put('Shot', loc=(x, 0., z), rot=(-200. * s, 0., 0.))
            t.values['Shot']['hit'] = s >= meet
    step(0)
    t.settle(60)
    run(t, 12., step)


def door(t):           # 28: the same two signals with a thin cube
    stand(t, (740., 830., 330.), (10., 0., 125.), 50.)
    person(t)
    for name, y in (('Post_1', -110.), ('Post_2', 110.)):
        cube(t, name, (0., y, 135.), WHITE, (.35, .35, 2.7))
    cube(t, 'Top', (0., 0., 285.), WHITE, (.35, 2.55, .3))
    cube(t, 'Slab', (0., 0., 122.), GREEN, (.16, 1.85, 2.4))

    def step(i):
        s = max(0., min(3.7, i / 60 - .6))
        x = -356. + V * s
        place(t, x)
        act(t, *(('walk', s) if 0 < s < 3.7 else ('idle', i / 60)))
        inside = abs(x) < BODY + 8.
        t.put('Slab', loc=(0., 0., AWAY if inside else 122.))
        t.values['Slab']['inside'] = inside
    step(0)
    t.settle(60)
    run(t, 6., step)


def copies(t):         # 30: only the first ball is pushed, and only it knows what to do at a hit
    stand(t, (330., 1330., 700.), (330., 0., 60.), 54.)
    person(t)
    ball(t, 'Sphere', 0., RED), ball(t, 'Copy1', -260., RED), ball(t, 'Copy2', 260., RED)
    state = [-230., 0.]

    def step(i):
        place(t, 820., turn=TURN + 180.)
        act(t, 'idle', i / 60)
        roll(t, 'Copy1', 60., -270., turned=0.), roll(t, 'Copy2', 230., 270., turned=0.)
        x, v = state
        there = x >= 820. - REACH
        roll(t, 'Sphere', x, z=AWAY if there else R)
        t.values['Sphere']['gone'] = there
        if i > 50 and not there:
            for _ in range(8):
                v += (50. * (820. - x) * 5 / 7 / MASS - .01 * v) / 480
                x += v / 480
            state[:] = [x, v]
    step(0)
    t.settle(60)
    run(t, 5.5, step)


TAKES = {'7.3-uses': uses, '7.3-door': door, '7.3-copies': copies}
