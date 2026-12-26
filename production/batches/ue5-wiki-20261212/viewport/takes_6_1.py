"""Lesson 6.1: why the camera is tied down before the ball is placed."""
from film import mix, smooth
from takes_5_1 import GOLD, WHITE, cube, run, stand
from takes_7_2 import R, ball, roll


def view(t):           # 10: the camera goes past a ball that rests (0-209), the camera rests and the ball rolls (210-419)
    eye, look = (0., 760., 260.), (0., 0., 60.)
    stand(t, eye, look, 50.)
    ball(t, 'Sphere')

    def step(i):
        if i < 210:
            x = mix(-230., 230., smooth(min(1., i / 200)))
            t.cam((eye[0] - x, *eye[1:]), (look[0] - x, *look[1:]))
            roll(t, 'Sphere', 0.)
        else:
            t.cam(eye, look)
            roll(t, 'Sphere', mix(-230., 230., smooth(min(1., (i - 210) / 200))))
    step(0)
    t.settle(60)
    run(t, 7., step)


TAKES = {'6.1-view': view}
