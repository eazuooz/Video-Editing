"""Lesson 7.1: one walk, seen from three places."""
from gait import FIT, TURN
from takes_5_1 import BLUE, GOLD, GREEN, PINK, WHITE, cube, run
from takes_5_3 import act, person, place, stand

BLOCKS = ((-420., -330., 1.5, WHITE), (-150., 340., 2.6, BLUE), (140., -340., 3.2, GOLD), (420., 330., 1.8, WHITE), (700., -330., 2.2, GREEN), (980., 340., 3., PINK), (-720., 330., 2., GREEN))


def views(t):          # 4: from behind (0-179), with the eyes of the figure (180-359), from above (360-539)
    stand(t, (-800., 90., 260.), (0., 0., 100.), 75.)
    person(t)
    for i, (x, y, high, color) in enumerate(BLOCKS):
        cube(t, f'Block{i}', (x, y, 50. * high), color, (1.8, 1.8, high))
    for name, y in (('Gate_1', -170.), ('Gate_2', 170.)):
        cube(t, name, (1150., y, 160.), WHITE, (.5, .5, 3.2))
    cube(t, 'Gate_3', (1150., 0., 345.), WHITE, (.5, 3.9, .5))

    def step(i):
        s, part = (i % 180) / 60, i // 180
        x = -430. + FIT / 4 * s
        place(t, x)
        act(t, 'walk', s)
        if part == 0:
            t.cam((x - 330., 55., 215.), (x + 260., 0., 110.), fov=70.)
        elif part == 1:
            t.put('Body', (x, 0., -900.))
            t.cam((x + 12., 0., 163.), (x + 900., 0., 140.), fov=80.)
        else:
            t.cam((x + 60., 0., 1250.), turn=(-89.9, 0., 0.), fov=58.)
    step(0)
    t.settle(60)
    run(t, 9., step)


TAKES = {'7.1-views': views}
