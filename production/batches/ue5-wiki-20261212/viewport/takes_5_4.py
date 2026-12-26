"""Lesson 5.4: standing (0-179), walking on the spot (180-359), and a jump between two stands (360-539), from one place."""
from takes_5_3 import act, person, place, stand
from takes_5_1 import run

RISE, HIGH = 1.1, 95.                # seconds in the air, height of the jump


def three(t):
    stand(t, (250., 640., 175.), (0., 0., 105.), 44.)
    person(t)

    def step(i):
        part, s = i // 180, (i % 180) / 60
        up = 0.
        if part == 1:
            act(t, 'walk', s)
        else:
            q = (s - .95) / RISE if part == 2 else -1.
            if 0 < q < 1:
                up = 4 * HIGH * q * (1 - q)
                act(t, 'walk', .30)             # one long step, held while the feet are off the floor
            else:
                act(t, 'idle', s)
        place(t, 0., up=90. + up)
        t.values['Body']['air'] = up > 0
    step(0)
    t.settle(60)
    run(t, 9., step)


TAKES = {'5.4-three': three}
