"""Lesson 3.1: one shape with many surfaces, one surface on many shapes. The room of 1.2 again."""
from film import mix, smooth
from takes_1_2 import CHAIR, CUBE, linear, path
from takes_2_1 import BALL, BRICK, CONE, DARK, GOLD, PLAIN, STEEL, STUFF, TUBE, WOOD, add, bare

ROCK, GLASS, OAK = map(STUFF, ('M_Rock_Basalt', 'M_Glass', 'M_Wood_Oak'))
ROUND = '/Game/StarterContent/Shapes/Shape_WideCapsule.Shape_WideCapsule'
RED, GREEN, BLUE, YELLOW = (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0)


def paint(t, color, *names):
    for n in names:
        t.do(f'mat {n} 0 {PLAIN}', f'param {n} 0 Color {color[0]} {color[1]} {color[2]}')
    return t.settle(6)


def three(t):          # 1, 2, 41: the same sphere as wood, metal and brick
    bare(t, (-470., -90., 165.), (0., 0., 52.))
    for name, y, stuff in (('Wood', -130, OAK), ('Metal', 0, GOLD), ('Brick', 130, BRICK)):
        add(t, name, BALL, (0, y, 50), mat=stuff)
    t.settle(60)
    path(t, (-470., -90., 165.), (-410., 90., 150.), 6., (0., 0., 52.), ease=linear)


def boxes(t):          # 3: another shape (60-149), then the first shape in another colour (210-299)
    bare(t, (-290., -170., 170.), (0., 0., 52.))
    add(t, 'Box', CUBE, (0, 0, 50), color=(.42, .42, .42))
    t.settle(50)
    t.hold(1.)
    t.do('remove Box')
    add(t, 'Box', ROUND, (0, 0, 0), color=(.42, .42, .42))
    t.settle(12)
    t.hold(1.5)
    t.do('remove Box')
    add(t, 'Box', CUBE, (0, 0, 50), color=(.42, .42, .42))
    t.settle(12)
    t.hold(1.)
    paint(t, RED, 'Box')
    t.hold(1.5)


def gold(t):           # 5: one colour, bright and dark parts
    bare(t, (-215., -60., 95.), (0., 0., 60.))
    add(t, 'Ball', BALL, (0, 0, 60), scale=(1.2, 1.2, 1.2), mat=GOLD)
    t.settle(60)
    path(t, (-215., -60., 95.), (-205., 80., 85.), 5., (0., 0., 60.), ease=linear)


def glass(t):          # 6: the chair behind the glass
    bare(t, (-300., -110., 95.), (0., 0., 58.))
    add(t, 'Ball', BALL, (0, 0, 60), scale=(1.2, 1.2, 1.2), mat=GLASS)
    add(t, 'Chair_far', CHAIR, (170, 10, 0), (0, 180, 0))
    t.settle(60)
    path(t, (-300., -110., 95.), (-300., 110., 95.), 5., (0., 0., 58.), ease=linear)


def rock(t):           # 8: the same rock on three shapes, one after another at 50, 105, 160
    bare(t, (-460., -70., 200.), (0., 0., 48.))
    for name, y, mesh, stuff in (('Tube', -135, TUBE, GOLD), ('Ball', 0, BALL, STEEL), ('Cone', 135, CONE, WOOD)):
        add(t, name, mesh, (0, y, 50), mat=stuff)
    t.settle(60)
    t.hold(50 / 60)
    for name in ('Ball', 'Tube', 'Cone'):
        t.do(f'mat {name} 0 {ROCK}').settle(10)
        t.hold(55 / 60)
    path(t, (-460., -70., 200.), (-440., 120., 190.), 3., (0., 0., 48.))


def ball(t):           # 26-28: the preview sphere; nothing connected (0-59), red (60-149), white (150-209)
    bare(t, (-230., 0., 85.), (0., 0., 60.))
    add(t, 'Ball', BALL, (0, 0, 60), scale=(1.2, 1.2, 1.2), color=(.012, .012, .012))
    t.settle(60)
    t.hold(1.)
    paint(t, RED, 'Ball')
    t.hold(1.5)
    paint(t, (1, 1, 1), 'Ball')
    t.hold(1.)


def test(t):           # 14: a preview may turn (0-71) and become a cube (72-161)
    bare(t, (-250., 0., 110.), (0., 0., 55.))
    add(t, 'Ball', BALL, (0, 0, 55), mat=BRICK)
    t.settle(60)
    t.play(1.2, lambda q, _: t.put('Ball', rot=(0, -120 * q, 0)), smooth)
    t.do('remove Ball')
    add(t, 'Box', CUBE, (0, 0, 55), (0, 20, 0), (.9, .9, .9), mat=BRICK)
    t.settle(12)
    t.play(1.5, lambda q, _: t.put('Box', rot=(0, mix(20, -60, q), 0)), smooth)


def shared(t):         # 34-38, 40: one material on two objects. red, green, blue, yellow (90 each), green 360, wood on the sphere 420, blue cube 510
    bare(t, (-360., -110., 170.), (0., 0., 52.))
    add(t, 'Ball', BALL, (0, -85, 50), color=RED)
    add(t, 'Box', CUBE, (0, 85, 50), (0, 28, 0), color=RED)
    t.settle(60)
    t.hold(1.5)
    for color in (GREEN, BLUE, YELLOW):
        paint(t, color, 'Ball', 'Box')
        t.hold(1.5)
    paint(t, GREEN, 'Ball', 'Box')
    t.hold(1.)
    t.do(f'mat Ball 0 {OAK}').settle(10)
    t.hold(1.5)
    paint(t, BLUE, 'Box')
    t.hold(1.5)


def slot(t):           # 30-33: grey (0-59), red (60-149), wood (150-239), grey again (240-329)
    bare(t, (-260., -150., 165.), (0., 20., 50.))
    add(t, 'Box', CUBE, (0, 0, 50), (0, 12, 0), color=(.42, .42, .42))
    t.settle(60)
    t.hold(1.)
    paint(t, RED, 'Box')
    t.hold(1.5)
    t.do(f'mat Box 0 {OAK}').settle(10)
    t.hold(1.5)
    paint(t, (.42, .42, .42), 'Box')
    t.hold(1.5)


TAKES = {'3.1-three': three, '3.1-boxes': boxes, '3.1-gold': gold, '3.1-glass': glass, '3.1-rock': rock, '3.1-ball': ball, '3.1-test': test,
         '3.1-shared': shared, '3.1-slot': slot}
FILL = {n: {} for n in TAKES}
