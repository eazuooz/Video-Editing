"""Lesson 7.4: the finished game: four cones to pick up, three balls that are pushed towards the person.

The way of the person and the pushes of the balls are worked out in play(); a ball counts as in 7.2 (kg cm / s^2, 109.456 kg).
"""
import math

from gait import FIT, TURN
from surfaces import shape
from takes_5_1 import BLUE, GOLD, run
from takes_5_3 import act, person, place, stand
from takes_7_2 import BODY, MASS, RED, WHITE, BALL, TUBE

CONE = '/Engine/BasicShapes/Cone.Cone'
V, AWAY, R = FIT / 4, -500., 34.
CONES = ((-230., -110.), (70., -240.), (310., 10.), (70., 190.))
PUSH = 16.
WAY = dict(win=((-450., 70.), *CONES), lose=((-450., 70.), CONES[0], CONES[1], CONES[2]), still=((-450., 70.), CONES[0], CONES[1]))
BALLS = dict(win=((-560., -330.), (560., -330.), (600., 330.)), lose=((-560., -330.), (330., -330.), (600., 330.)), still=((-560., -330.), (330., -330.), (600., 330.)))


def play(kind, frames, wait=40):
    """The state of every picture: person (x, y, heading, walked seconds or None), balls, cones left, count, result."""
    way, balls = WAY[kind], [[x, y, 0., 0., 0.] for x, y in BALLS[kind]]
    marks = [0.]
    for a, b in zip(way, way[1:]):
        marks.append(marks[-1] + math.dist(a, b))
    left, count, result, stopped, out, heading = [True] * 4, 0, None, None, [], None
    hidden = [False] * 3
    for i in range(frames):
        s = max(0., (i - wait) / 60)
        gone = min(V * s, marks[-1]) if stopped is None else stopped
        k = max(n for n, m in enumerate(marks[:-1]) if m <= gone + 1e-6)
        q = (gone - marks[k]) / (marks[k + 1] - marks[k])
        x, y = (a + (b - a) * q for a, b in zip(way[k], way[k + 1]))
        aim = math.degrees(math.atan2(way[k + 1][1] - way[k][1], way[k + 1][0] - way[k][0]))
        heading = aim if heading is None else heading + ((aim - heading + 180) % 360 - 180) * .16
        walking = 0 < s and gone < marks[-1] and stopped is None
        if kind == 'still':
            result = result or 'before'
        for n, (cx, cy) in enumerate(CONES):
            if left[n] and result is None and math.dist((x, y), (cx, cy)) < BODY + 18.:
                left[n] = False
                count += 1
                if count == 4:
                    result = 'FINISHED!!'
        for n, b in enumerate(balls):
            if hidden[n]:
                continue
            for _ in range(8):
                for c, to in enumerate((x, y)):
                    push = PUSH * (to - b[c]) * 5 / 7 / MASS if result is None and s > 0 else 0.
                    b[2 + c] += (push - .35 * b[2 + c]) / 480
                    b[c] += b[2 + c] / 480
            b[4] += math.hypot(b[2], b[3]) / 60
        for n, b in enumerate(balls):                # balls do not run into each other
            for m in range(n):
                c, d = balls[m], math.dist(b[:2], balls[m][:2])
                if 0 < d < 2 * R + 6 and not (hidden[n] or hidden[m]):
                    for q in (0, 1):
                        u = (b[q] - c[q]) / d
                        b[q], c[q] = b[q] + u * (2 * R + 6 - d) / 2, c[q] - u * (2 * R + 6 - d) / 2
                        b[2 + q], c[2 + q] = b[2 + q] + u * 12, c[2 + q] - u * 12
        for n, b in enumerate(balls):
            if not hidden[n] and result is None and math.dist((x, y), b[:2]) < BODY + R:
                hidden[n], result = True, 'GAME OVER'
        if result in ('FINISHED!!', 'GAME OVER') and stopped is None:
            stopped = gone
        clock = out[-1]['time'] if out and result else int(i / 60)
        out.append(dict(person=(x, y, heading, s if walking else None), balls=[(b[0], b[1], math.degrees(math.atan2(b[3], b[2])), b[4], h) for b, h in zip(balls, hidden)],
                        cones=list(left), count=count, time=clock, result=result))
    return out


def game(kind, seconds):
    def take(t):
        stand(t, (30., 1010., 640.), (30., -20., 20.), 50.)
        person(t)
        for n, (x, y) in enumerate(CONES):
            shape(t, f'Cone{n}', CONE, (x, y, 40.), scale=(.62, .62, .8), Color=GOLD, Roughness=.45)
        for n in range(3):
            shape(t, f'Ball{n}', BALL, (0., 0., AWAY), scale=(2 * R / 100,) * 3, Color=RED, Roughness=.45)
            shape(t, f'Ball{n}_band', TUBE, (0., 0., AWAY), scale=(2.02 * R / 100, 2.02 * R / 100, .1), Color=WHITE, Roughness=.5)
        states = play(kind, round(seconds * 60))

        def step(i):
            now = states[i]
            x, y, heading, s = now['person']
            place(t, x, y=y, turn=TURN + heading)
            act(t, *(('idle', i / 60) if s is None else ('walk', s)))
            for n, there in enumerate(now['cones']):
                t.put(f'Cone{n}', loc=(*CONES[n], 40. if there else AWAY))
            for n, (bx, by, yaw, rolled, hidden) in enumerate(now['balls']):
                for part in ('', '_band'):
                    t.put(f'Ball{n}{part}', (bx, by, AWAY if hidden else R), (-math.degrees(rolled / R), yaw, 0.))
            t.values['Game'] = dict(count=now['count'], time=now['time'], result=now['result'] if now['result'] != 'before' else None)
        step(0)
        t.settle(60)
        run(t, seconds, step)
    return take


TAKES = {'7.4-win': game('win', 9.5), '7.4-lose': game('lose', 6.), '7.4-still': game('still', 5.)}
