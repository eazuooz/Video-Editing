"""Lesson 2.3: trees and grass that are strewn over a floor, a wall to stick pictures on, and a small finished level with a way through it.

The trees are cones on a trunk; everything is made from the basic shapes of the engine.
"""
import math

from film import mix, smooth
from gait import FIT, TURN
from surfaces import shape, tune
from takes_1_2 import CUBE
from takes_2_1 import BALL, TUBE
from takes_5_1 import BLUE, GOLD, GREEN, WHITE, cube, run
from takes_5_3 import act, person, place, stand

CONE, AWAY = '/Engine/BasicShapes/Cone.Cone', -900.
LEAF, DARK, BARK, GRASS = (.03, .2, .06), (.015, .12, .05), (.16, .08, .035), (.09, .33, .04)
TREES = [(-520., -420., 1.15), (-330., -190., .8), (-120., -430., 1.), (90., -230., 1.25), (330., -440., .9), (520., -200., 1.05), (690., -470., 1.2),
         (-640., -80., .95), (-90., 40., .75), (270., -30., .9), (600., 90., .8), (-430., 130., 1.05)]


def tree(t, k, x, y, high):
    """Trunk and three cones; returns the parts with their heights."""
    parts = [(f'T{k}_0', TUBE, 25., (.16, .16, .5), BARK), (f'T{k}_1', CONE, 95., (1.35, 1.35, 1.1), DARK), (f'T{k}_2', CONE, 150., (1.05, 1.05, .95), LEAF), (f'T{k}_3', CONE, 200., (.75, .75, .8), LEAF)]
    out = []
    for name, mesh, z, size, color in parts:
        shape(t, name, mesh, (x, y, AWAY), (0., 37. * k, 0.), tuple(v * high for v in size), Color=color, Roughness=.8)
        out.append((name, z * high, tuple(v * high for v in size)))
    return x, y, out


def strewn(t):         # 6: first one tree, then many of the same; tufts of grass between them
    stand(t, (40., 1050., 480.), (40., -130., 70.), 52.)
    wood = [tree(t, k, *p) for k, p in enumerate(TREES)]
    tufts = []
    for k in range(26):
        a = k * 2.399963
        x, y = 60. * math.sqrt(k + 1) * 2.1 * math.cos(a) + 40., 60. * math.sqrt(k + 1) * 1.25 * math.sin(a) + 60.
        for n, (dx, dy, lean) in enumerate(((0., 0., 0.), (9., 5., 14.), (-8., 6., -14.))):
            name = f'G{k}_{n}'
            shape(t, name, CONE, (x + dx, y + dy, AWAY), (lean, 0., lean), (.07, .07, .34), Color=GRASS, Roughness=.8)
            tufts.append((name, x + dx, y + dy, k))

    def step(i):
        s = i / 60
        for k, (x, y, parts) in enumerate(wood):
            q = smooth(max(0., min(1., (s - (.2 if k == 9 else 1. + .13 * k)) / .35)))
            for name, z, size in parts:
                t.put(name, (x, y, z * q if q else AWAY), None, tuple(max(.001, v * q) for v in size))
        for name, x, y, k in tufts:
            q = smooth(max(0., min(1., (s - 1.6 - .04 * k) / .3)))
            t.put(name, (x, y, 17. * q if q else AWAY))
    step(0)
    t.settle(60)
    run(t, 5., step)


def wall(t):           # 6: a clean wall and floor; the pictures are laid on it in the lesson
    stand(t, (230., 900., 260.), (0., 40., 120.), 54.)
    cube(t, 'Wall', (0., -30., 260.), (.5, .44, .37), (16., .3, 5.2))
    cube(t, 'Edge', (0., -8., 9.), WHITE, (16., .16, .18))

    def step(i):
        q = smooth(i / 299)
        t.cam((mix(230., 130., q), mix(900., 820., q), 260.), (0., 40., 120.), fov=54.)
    step(0)
    t.settle(60)
    run(t, 5., step)


PILLARS = [(-420. + 210. * k, y) for k in range(5) for y in (-190., 190.)]
ORBS = [-440. + 95. * k for k in range(10)]


def path(t):           # 32, 36, 45: one kind of pillar used ten times, a row of lights leads to the gate
    stand(t, (-1300., 120., 440.), (60., 5., 60.), 52.)        # from behind the one who walks, so that no pillar hides the way
    person(t)
    cube(t, 'Way', (40., 0., 1.), (.5, .42, .3), (12.4, 1.7, .02))
    for k, (x, y) in enumerate(PILLARS):
        shape(t, f'P{k}', TUBE, (x, y, 110.), scale=(.5, .5, 2.2), Color=WHITE, Roughness=.6)
        cube(t, f'C{k}', (x, y, 230.), BLUE, (.72, .72, .2))
    for name, y in (('Gate_1', -150.), ('Gate_2', 150.)):
        cube(t, name, (640., y, 160.), GOLD, (.45, .45, 3.2))
    cube(t, 'Gate_3', (640., 0., 340.), GOLD, (.45, 3.45, .4))
    for k, x in enumerate(ORBS):
        shape(t, f'O{k}', BALL, (x, 0., 60.), scale=(.24, .24, .24), Color=(1., .75, .15), Glow=3., Roughness=.4)
    for k, (x, y, high) in enumerate(((-260., -430., 1.), (160., -460., 1.2), (470., -400., .9), (380., 420., .8), (820., -260., 1.1), (850., 230., 1.))):
        x, y, parts = tree(t, k, x, y, high)
        for name, z, size in parts:
            t.put(name, (x, y, z))

    def step(i):
        s = max(0., min(5.4, i / 60 - .4))
        x = -520. + FIT / 4 * s
        place(t, x)
        act(t, *(('walk', s) if 0 < s < 5.4 else ('idle', i / 60)))
        for k, at in enumerate(ORBS):
            t.put(f'O{k}', (at, 0., AWAY if x > at - 30. else 60. + 7. * math.sin(i / 16 + k)))
    step(0)
    t.settle(60)
    run(t, 6.5, step)


TAKES = {'2.3-strewn': strewn, '2.3-wall': wall, '2.3-path': path}
