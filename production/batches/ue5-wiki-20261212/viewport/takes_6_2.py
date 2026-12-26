"""Lesson 6.2: the same rule on two computers. The slow one draws ten pictures a second, the fast one sixty."""
from takes_2_1 import CONE
from surfaces import shape
from takes_5_1 import BLUE, GOLD, WHITE, cube, run, stand
from takes_7_2 import RED, ball, roll

FIRST, SLOW = -430., 6              # start, pictures of the film for one tick of the slow computer


def lanes(t):          # 13, 20: the same way for every tick (0-269), the same way for every second (270-599)
    stand(t, (120., 1230., 560.), (120., 0., 60.), 57.)
    ball(t, 'Fast', -170., BLUE)
    ball(t, 'Slow', 190., RED)
    cube(t, 'Goal', (520., 10., 1.), WHITE, (.1, 7., .03))

    def step(i):
        part, k = divmod(i, 270) if i < 270 else (1, i - 270)
        k = max(0, k - 24)
        slow = k - k % SLOW
        if part == 0:
            fast_x, slow_x = 4. * min(k, 237), 4. * (slow // SLOW)
        else:
            fast_x, slow_x = (min(950., 230. * q / 60) for q in (k, slow))
        roll(t, 'Fast', FIRST + fast_x, -170.)
        roll(t, 'Slow', FIRST + slow_x, 190.)
        t.values['Fast']['ticks'], t.values['Slow']['ticks'] = k, k // SLOW
    step(0)
    t.settle(60)
    run(t, 10., step)


TAKES = {'6.2-lanes': lanes}
