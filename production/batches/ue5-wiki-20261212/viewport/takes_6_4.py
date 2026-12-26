"""Lesson 6.4: a light that is on only while the ball is inside the area, and two places that do something to a walker.
The areas themselves are drawn on the picture."""
from film import mix, smooth
from gait import FIT
from takes_2_1 import BALL
from surfaces import shape, tune
from takes_5_1 import WHITE, cube, run, stand
from takes_5_3 import act, person, place
from takes_7_2 import R, RED, ball, roll

ZONE = (-140., -140., 0., 140., 140., 200.)
GLOW = 'Lamp.PointLightComponent.'


def lamp(t):           # 31: comes in (about 90), rests, goes out (about 280)
    stand(t, (60., 1060., 420.), (0., 0., 120.), 50.)
    t.do('rot DirectionalLight -28 -55 0')
    ball(t, 'Sphere')
    cube(t, 'Post', (0., -230., 130.), WHITE, (.12, .12, 2.6))
    shape(t, 'Bulb', BALL, (0., -230., 285.), scale=(.55, .55, .55), Color=(1., .72, .3), Roughness=.6)
    t.do('actor Lamp /Script/Engine.PointLight 0 -190 285', f'set {GLOW}IntensityUnits Unitless', f'set {GLOW}LightColor (R=255,G=205,B=130,A=255)', f'set {GLOW}AttenuationRadius 900', f'set {GLOW}CastShadows False')

    def step(i):
        s = i / 60
        x = mix(-460., 0., smooth(min(1., max(0., s - .5) / 2.))) if s < 3.6 else mix(0., 460., smooth(min(1., (s - 3.6) / 2.)))
        roll(t, 'Sphere', x)
        inside = abs(x) < 140. + R
        tune(t, 'Bulb', Glow=14. if inside else 0.)
        t.give(GLOW + 'Intensity', 26000. if inside else 0.)
        t.values['Sphere']['inside'] = inside
    step(0)
    t.settle(60)
    run(t, 6.5, step)


def places(t):         # 8: over a finish line (0-239), into a hot floor (240-479)
    stand(t, (640., 900., 330.), (40., 0., 95.), 50.)
    person(t)
    away = (0., 0., -500.)
    tiles = [(i, k) for i in range(2) for k in range(10)]
    for i, k in tiles:
        cube(t, f'Tile{i}{k}', away, WHITE if (i + k) % 2 else (.02, .02, .02), (.36, .36, .02))
    for n in (0, 1):
        cube(t, f'Pole{n}', away, WHITE, (.14, .14, 3.))
    cube(t, 'Banner', away, (.8, .08, .05), (.1, 3.9, .5))
    shape(t, 'Hot', '/Engine/BasicShapes/Cube.Cube', away, scale=(3.4, 3.6, .04), Color=(1., .05, .004), Roughness=.5)
    tune(t, 'Hot', Glow=.35)

    def step(i):
        s, first = (i % 240) / 60, i < 240
        for a, k in tiles:
            t.put(f'Tile{a}{k}', loc=(40. + 36. * a, -162. + 36. * k, 1.) if first else away)
        for n, y in ((0, -190.), (1, 190.)):
            t.put(f'Pole{n}', loc=(58., y, 150.) if first else away)
        t.put('Banner', loc=(58., 0., 275.) if first else away)
        t.put('Hot', loc=away if first else (150., 0., 2.))
        walked = max(0., min(3., s - .4))
        x = -260. + FIT / 4 * walked
        place(t, x)
        act(t, *(('walk', walked) if 0 < walked < 3. else ('idle', s)))
        t.values['Body']['over'] = x > 58. if first else x > -20.
    step(0)
    t.settle(60)
    run(t, 8., step)


TAKES = {'6.4-lamp': lamp, '6.4-places': places}
