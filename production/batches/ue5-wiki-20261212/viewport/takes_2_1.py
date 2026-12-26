"""Lesson 2.1: one mesh, many actors; parts attached to one actor. Same room as lesson 1.2."""
import math

from film import mix, smooth
from takes_1_2 import CHAIR, CUBE, ROOM, SUN, TABLE, linear, path, room

BALL, CONE, TUBE, PLANE = (f'/Engine/BasicShapes/{n}.{n}' for n in ('Sphere', 'Cone', 'Cylinder', 'Plane'))
PLAIN = '/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial'
STUFF = lambda name: f'/Game/StarterContent/Materials/{name}.{name}'
BRICK, GOLD, STEEL, WOOD, GRASS, DARK = map(STUFF, ('M_Brick_Clay_New', 'M_Metal_Gold', 'M_Metal_Steel', 'M_Wood_Pine', 'M_Ground_Grass', 'M_Wood_Walnut'))


def add(t, name, mesh, loc, rot=(0, 0, 0), scale=(1, 1, 1), mat=None, color=None):
    """Place a shape and remember its values; color = (r, g, b) on the plain material."""
    t.do(f'mesh {name} {mesh} ' + ' '.join(f'{v:.3f}' for v in (*loc, *rot, *scale)))
    if mat or color:
        t.do(f'mat {name} 0 {mat or PLAIN}')
    if color:
        t.do(f'param {name} 0 Color {color[0]} {color[1]} {color[2]}')
    return t.put(name, loc, rot, scale)


def bare(t, eye, target, icons=0, settle=60, fov=None):
    t.do(ROOM, SUN, f'show BillboardSprites {icons}', 'show Grid 0', 'select -', 'gizmo none', 'view lit')
    t.cam(eye, target, fov=fov)
    return settle


def ten(t):           # 1, 3, 43: ten chairs from one mesh, only one is pulled back
    bare(t, (-760., -330., 420.), (30., 0., 10.))
    n = 0
    for x, y in ((-200, -300), (-200, 300), (130, -520), (130, 0), (130, 520)):
        t.do(f'mesh Table_{n} {TABLE} {x} {y} 0')
        for side in (-117, 117):
            n += 1
            add(t, f'Chair_{n:02d}', CHAIR, (x, y + side, 0), (0, 90 if side < 0 else -90, 0))
    t.settle(70)
    t.hold(1.6)
    t.do('select Chair_03')           # front row, on the right side
    t.hold(.4)
    t.play(1.6, lambda q, _: t.put('Chair_03', mix((-200., 183., 0.), (-330., 130., 0.), q), (0, mix(90, 48, q), 0)))
    t.hold(2.)


def actors(t):        # 3: chair, light, camera are all actors
    room(t, 'TAB', (-470., -250., 260.), (0., 20., 80.))
    t.do('actor Camera /Script/Engine.CameraActor -150 250 165 -18 -62 0', 'actor Lamp /Script/Engine.PointLight 40 -20 215', 'set Lamp.PointLightComponent.Intensity 8',
         'show BillboardSprites 1').settle(60)
    t.hold(.6)
    for name in ('Chair_A', 'Lamp', 'Camera'):
        t.do('select ' + name)
        t.hold(1.3)


def empty(t):         # 4: what stays when the furniture is gone
    bare(t, (-620., -330., 300.), (40., 20., 90.), 1)
    wall = '/Engine/BasicShapes/Cube.Cube'
    add(t, 'Wall_1', wall, (330, 0, 140), scale=(.2, 7.4, 2.8), color=(.62, .6, .56))
    add(t, 'Wall_2', wall, (-20, 360, 140), scale=(7.2, .2, 2.8), color=(.62, .6, .56))
    t.do(f'mesh Table {TABLE} 0 0 0', f'mesh Chair_A {CHAIR} 0 -117 0 0 90 0', f'mesh Chair_B {CHAIR} 0 117 0 0 -90 0').settle(60)
    t.hold(1.2)
    t.do('hide Table 1', 'hide Chair_A 1', 'hide Chair_B 1').settle(4)
    t.hold(1.2)
    t.do('select Wall_1 Wall_2')
    t.hold(1.2)
    t.do('select DirectionalLight')
    t.hold(1.2)
    t.do('select PlayerStart')
    t.hold(1.6)


def three(t):         # 5: three people, three cubes
    bare(t, (-520., 0., 190.), (0., 0., 55.))
    add(t, 'Small', CUBE, (-60, -210, 32), (0, 24, 0), (.64, .64, .64), WOOD)
    add(t, 'Middle', CUBE, (60, 0, 87), (35.26, 20, 45), (1, 1, 1), STEEL)
    add(t, 'Large', CUBE, (40, 250, 70), (0, -18, 0), (1.4, 1.4, 1.4), BRICK)
    t.settle(60)
    a, b = (-520., -60., 190.), (-500., 60., 190.)
    path(t, a, b, 4., (0., 10., 60.), ease=linear)


def mesh(t):          # 7: points and faces, moved and turned without changing shape
    bare(t, (-250., -120., 130.), (0., 0., 48.))
    add(t, 'Chair', CHAIR, (0, 0, 0), (0, -120, 0))
    t.do('view wireframe').settle(30)
    t.hold(1.6)
    t.do('view lit', 'select Chair', 'gizmo move').settle(8)
    t.hold(.8)
    t.play(1.2, lambda q, _: t.put('Chair', (0, mix(0, 85, q), 0)))
    t.do('gizmo rotate')
    t.play(1.5, lambda q, _: t.put('Chair', rot=(0, mix(-120, -30, q), 0)))
    t.hold(1.)


def drop(t):          # 8: the cube is dragged in and let go beside the table
    room(t, 'TAB', (-470., -250., 260.), (0., 40., 50.))
    add(t, 'Cube', CUBE, (-260, 560, 50))
    t.settle(20)
    t.hold(.3)
    t.play(1.9, lambda q, _: t.put('Cube', mix((-260., 560., 50.), (-150., 200., 50.), q)))
    t.do('select Cube', 'gizmo move')
    t.hold(1.6)


def depth(t):         # 9: beside the table on screen, far behind it in the room
    room(t, 'TAB', (-420., -40., 95.), (0., 10., 60.))
    add(t, 'Cube', CUBE, (420, 300, 50), scale=(1.5, 1.5, 1.5), color=(.95, .55, .12))
    t.put('Cube', (420, 330, 75)).settle(30)
    t.hold(1.8)
    t.play(2., lambda q, _: t.cam(mix((-420., -40., 95.), (150., 110., 900.), q), turn=(mix(aim_of((-420., -40., 95.), (0., 10., 60.))[0], -90, q), mix(aim_of((-420., -40., 95.), (0., 10., 60.))[1], 0, q), 0)))
    t.hold(1.6)
    t.play(1.8, lambda q, _: t.cam(mix((150., 110., 900.), (160., -760., 70.), q), turn=(mix(-90, 0, q), mix(0, 90, q), 0)))
    t.hold(1.2)


def aim_of(eye, target):
    from film import aim
    return aim(eye, target)


def handles(t):       # 10: three kinds of handle (45 frames each)
    bare(t, (-260., -170., 190.), (0., 0., 58.))
    add(t, 'Cube', CUBE, (0, 0, 50))
    t.settle(40).do('select Cube')
    for kind in ('move', 'rotate', 'scale'):
        t.do('gizmo ' + kind).settle(4)
        t.hold(.75)


def ninety(t):        # 11, 12: a quarter turn nobody can see, then with a long side
    bare(t, (0., 0., 520.), (0., 0., 0.))
    t.cam((0., 0., 520.), turn=(-90, 0, 0))
    add(t, 'Cube', CUBE, (0, 0, 50))
    t.settle(40).do('select Cube', 'gizmo rotate', 'axis z')
    t.hold(.8)
    t.play(2., lambda q, _: t.put('Cube', rot=(0, mix(0, 90, q), 0)))
    t.hold(1.4)
    t.do('gizmo scale', 'axis x')
    t.play(1.4, lambda q, _: t.put('Cube', scale=(mix(1, 2.6, q), 1, 1)))
    t.hold(.6)
    t.do('gizmo rotate', 'axis z')
    t.play(2., lambda q, _: t.put('Cube', rot=(0, mix(90, 180, q), 0)))
    t.do('axis none')
    t.hold(1.4)


def car(t):           # 14: the whole car, or one wheel
    bare(t, (-250., -430., 230.), (30., 0., 40.))
    body, tire, rim = (.75, .1, .08), (.03, .03, .035), (.85, .85, .8)
    add(t, 'Car', CUBE, (0, 0, 62), scale=(2.5, 1.2, .42), color=body)
    add(t, 'Cabin', CUBE, (-15, 0, 103), scale=(1.25, 1.04, .42), color=(.1, .16, .22))
    t.do('attach Cabin Car')
    for name, x, y in (('Wheel_FL', 78, -66), ('Wheel_FR', 78, 66), ('Wheel_BL', -78, -66), ('Wheel_BR', -78, 66)):
        add(t, name, TUBE, (x, y, 34), (0, 0, 90), (.68, .68, .24), color=tire)
        add(t, name + '_hub', CUBE, (x, y + (-13 if y < 0 else 13), 34), (45, 0, 0), (.46, .02, .1), color=rim)
        t.do(f'attach {name}_hub {name}', f'attach {name} Car')
    t.settle(50)
    t.hold(.6)
    t.do('select Car', 'gizmo move', 'axis x')
    t.hold(.4)
    t.play(1.8, lambda q, _: t.do(f'loc Car {mix(0, 130, q):.3f} 0 62'))
    t.do('axis none')
    t.hold(.4)
    t.do('select Wheel_FL', 'gizmo rotate', 'axis z')
    t.hold(.4)
    t.play(1.5, lambda q, _: t.do(f'rot Wheel_FL 0 {mix(0, 34, q):.3f} 90'))
    t.hold(1.4)


def trs(t):           # 16: location, rotation, scale
    bare(t, (-330., -210., 230.), (0., 20., 60.))
    add(t, 'Cube', CUBE, (0, 0, 50), mat=WOOD)
    t.settle(40).do('select Cube', 'gizmo move', 'axis y')
    t.hold(.7)
    t.play(1.3, lambda q, _: t.put('Cube', (0, mix(0, 90, q), 50)))
    t.do('gizmo rotate', 'axis z')
    t.play(1.3, lambda q, _: t.put('Cube', rot=(0, mix(0, 45, q), 0)))
    t.do('gizmo scale', 'axis all')
    t.play(1.3, lambda q, _: t.put('Cube', (0, 90, 50 * mix(1, 1.5, q)), scale=(mix(1, 1.5, q),) * 3))
    t.do('axis none')
    t.hold(1.2)


def xyz(t):           # 17, 18: red X, green Y, blue Z; +100 is one metre
    bare(t, (-360., -260., 210.), (0., 0., 90.))
    add(t, 'Cube', CUBE, (0, 0, 50))
    t.settle(40).do('select Cube', 'gizmo move')
    t.hold(.5)
    for axis, way in (('x', (90, 0, 0)), ('y', (0, 90, 0))):
        t.do('axis ' + axis)
        t.play(.9, lambda q, _: t.put('Cube', tuple(v * q + b for v, b in zip(way, (0, 0, 50)))))
        t.play(.7, lambda q, _: t.put('Cube', tuple(v * (1 - q) + b for v, b in zip(way, (0, 0, 50)))))
    t.do('axis z')
    t.play(1.6, lambda q, _: t.put('Cube', (0, 0, 50 + 100 * q)))
    t.do('axis none')
    t.hold(1.6)
    t.play(1.2, lambda q, _: t.put('Cube', (0, 0, 150 - 100 * q)))      # typed or dragged number
    t.hold(.6)


def floor(t):         # 19-21: the location is the centre; edge of a thin floor, seen from the side
    bare(t, (0., -520., 60.), (0., 0., 60.))
    t.do('hide Floor 1')
    add(t, 'Board', CUBE, (0, 0, -1), scale=(9, 1.02, .02), color=(.35, .38, .42))
    add(t, 'Cube', CUBE, (0, 0, 130), color=(.95, .55, .12))
    t.cam((0., -520., 42.), turn=(0, 90, 0), fov=62).settle(50).do('select Cube', 'gizmo move', 'axis z')
    t.hold(.5)
    t.play(1.6, lambda q, _: t.put('Cube', (0, 0, mix(130, 0, q))))
    t.hold(1.8)
    t.play(1.4, lambda q, _: t.put('Cube', (0, 0, mix(0, 50, q))))
    t.hold(1.8)
    t.do('gizmo scale')
    t.play(1.6, lambda q, _: t.put('Cube', scale=(1, 1, mix(1, 2, q))))
    t.hold(1.6)
    t.do('gizmo move')
    t.play(1.4, lambda q, _: t.put('Cube', (0, 0, mix(50, 100, q))))
    t.hold(1.)


def feet(t):          # 22: the chair grows from its feet, the cube from its centre
    bare(t, (-330., -10., 95.), (0., -10., 62.))
    add(t, 'Chair', CHAIR, (0, -110, 0), (0, 150, 0))
    add(t, 'Cube', CUBE, (0, 115, 40), scale=(.8, .8, .8), color=(.95, .55, .12))
    t.settle(50).do('select Chair', 'gizmo scale', 'axis all')
    t.hold(.8)
    t.play(1.6, lambda q, _: t.put('Chair', scale=(mix(1, 1.45, q),) * 3))
    t.hold(.6)
    t.do('select Cube')
    t.play(1.6, lambda q, _: t.put('Cube', scale=(mix(.8, 1.16, q),) * 3))
    t.do('axis none')
    t.hold(1.4)


def swap(t):          # 23: another mesh in the same actor
    bare(t, (-280., -170., 180.), (0., 0., 55.))
    for i, kind in enumerate((CUBE, CONE, BALL, CUBE)):
        if i:
            t.do('remove Cube')          # one actor, another mesh: the shape before must not stay
        add(t, 'Cube', kind, (0, 0, 50), mat=WOOD)
        t.do('select Cube', 'gizmo move').settle(30 if kind == CUBE else 6)
        t.hold(1.)


def dress(t):         # 24: another surface on the same cube
    bare(t, (-250., -150., 160.), (0., 0., 52.))
    add(t, 'Cube', CUBE, (0, 0, 50))
    t.settle(40)
    t.hold(.8)
    for stuff in (BRICK, GOLD, WOOD):
        t.do('mat Cube 0 ' + stuff).settle(12)
        t.hold(1.1)


def pair(t):          # 25: one mesh, two surfaces
    bare(t, (-330., -20., 150.), (0., 0., 52.))
    add(t, 'Box_wood', CUBE, (0, -95, 50), (0, 15, 0), mat=WOOD)
    add(t, 'Box_metal', CUBE, (0, 95, 50), (0, -15, 0), mat=STEEL)
    t.settle(50)
    path(t, (-330., -60., 150.), (-330., 60., 150.), 3.4, (0., 0., 52.), ease=linear)


def ball(t):          # 27: the ball belongs to the cube
    bare(t, (-380., -240., 240.), (0., 30., 80.))
    add(t, 'Cube', CUBE, (0, -40, 50), mat=WOOD)
    add(t, 'Sphere', BALL, (0, -40, 50), scale=(.8, .8, .8), mat=GOLD)
    t.do('attach Sphere Cube').settle(40).do('select Sphere', 'gizmo move', 'axis z')
    t.hold(.6)
    t.play(1.2, lambda q, _: t.do(f'loc Sphere 0 -40 {mix(50, 140, q):.3f}'))
    t.hold(.5)
    t.do('select Cube', 'axis y')
    t.play(1.5, lambda q, _: t.do(f'loc Cube 0 {mix(-40, 100, q):.3f} 50'))
    t.hold(.7)
    t.do('select Sphere', 'axis y')
    t.play(1.4, lambda q, _: t.do(f'loc Sphere 0 {mix(100, 10, q):.3f} 140'))
    t.do('axis none')
    t.hold(1.)


def two(t):           # 28-31: Cube1 is measured from Cube
    base = (-60., -90., 50.)
    bare(t, (-430., -330., 330.), (20., -20., 70.))
    add(t, 'Cube', CUBE, base, mat=BRICK)
    add(t, 'Cube1', CUBE, base, mat=BRICK)
    t.do('attach Cube1 Cube')

    def child(x, y, z):
        t.values['Cube1']['loc'] = (x, y, z)
        t.do(f'loc Cube1 {base[0] + x:.3f} {base[1] + y:.3f} {base[2] + z:.3f}')
    child(0., 0., 0.)
    t.settle(50).do('select Cube1', 'gizmo move')
    t.hold(1.5)                                                          # 0-89: only one is visible
    for axis, a, b in (('x', (0, 0, 0), (50, 0, 0)), ('y', (50, 0, 0), (50, 50, 0)), ('z', (50, 50, 0), (50, 50, 50))):
        t.do('axis ' + axis)
        t.play(1., lambda q, _: child(*mix(a, b, q)))
        t.hold(.35)
    t.do('axis none')
    t.hold(1.)                                                           # until 393
    t.play(1.2, lambda q, _: child(*mix((50, 50, 50), (0, 0, 0), q)))    # back to the parent, not to the middle of the room
    t.hold(1.)
    t.play(1.2, lambda q, _: child(*mix((0, 0, 0), (50, 50, 50), q)))
    t.hold(.4)
    t.do('mat Cube1 0 ' + WOOD).settle(10).do('select Cube', 'gizmo rotate', 'axis z')
    t.hold(.4)
    t.play(1.6, lambda q, _: t.put('Cube', rot=(0, mix(0, 70, q), 0)))
    t.hold(.6)
    t.do('select Cube1', 'gizmo rotate', 'axis z')
    t.hold(.3)
    t.play(1.6, lambda q, _: t.do(f'rot Cube1 0 {mix(70, 115, q):.3f} 0'))
    t.do('axis none')
    t.hold(1.2)


def origin(t):        # 30: 0, 0, 0 of a part is its parent, not the middle of the room (blue disc)
    base = (-50., -230., 50.)
    bare(t, (-640., -150., 400.), (0., -105., 45.))
    add(t, 'Middle', TUBE, (0, 0, 1), scale=(.8, .8, .02), color=(.02, .2, .8))
    add(t, 'Cube', CUBE, base, mat=BRICK)
    add(t, 'Cube1', CUBE, base, mat=WOOD)
    t.do('attach Cube1 Cube')

    def child(x, y, z):
        t.values['Cube1']['loc'] = (x, y, z)
        t.do(f'loc Cube1 {base[0] + x:.3f} {base[1] + y:.3f} {base[2] + z:.3f}')
    child(50., 50., 50.)
    t.settle(50).do('select Cube1', 'gizmo move')
    t.hold(2.)                                                           # 0-119
    t.play(1.2, lambda q, _: child(*mix((50, 50, 50), (0, 0, 0), q)))    # 120-191: into its parent
    t.hold(1.)                                                           # until 251
    t.play(.8, lambda q, _: child(*mix((0, 0, 0), (50, 50, 50), q)))     # until 299
    t.hold(.2).do('select Cube', 'axis y')
    t.play(1.5, lambda q, _: t.put('Cube', (base[0], mix(base[1], 40, q), base[2])))          # until 401: both move, the three numbers stay
    t.do('axis none')
    t.hold(1.)


def lid(t):           # 34: a lid that must open stays a part of its own
    bare(t, (-300., -210., 210.), (0., 0., 60.))
    for name, loc, size in (('Bottom', (0, 0, 5), (1.2, 1.6, .1)), ('Front', (-55, 0, 45), (.1, 1.6, .7)), ('Back', (55, 0, 45), (.1, 1.6, .7)),
                            ('Left', (0, -75, 45), (1., .1, .7)), ('Right', (0, 75, 45), (1., .1, .7))):
        add(t, name, CUBE, loc, scale=size, mat=DARK)
    add(t, 'Glow', BALL, (0, 0, 34), scale=(.5, .5, .5), mat=GOLD)
    add(t, 'Lid', CUBE, (0, 0, 86), scale=(1.24, 1.64, .1), mat=WOOD)

    def turn(angle):
        a = math.radians(angle)
        t.put('Lid', (60 - 60 * math.cos(a), 0, 81 + 60 * math.sin(a) + 5 * math.cos(a)), (-angle, 0, 0))
    turn(0.)
    t.settle(50).do('select Lid')
    t.hold(.9)
    t.play(1.6, lambda q, _: turn(105 * q))
    t.hold(1.2)
    t.play(1.2, lambda q, _: turn(105 * (1 - q)))
    t.hold(.6)


def copies(t):        # 35, 38: the saved shape twice; own place and size, shared surface
    bare(t, (-470., -20., 230.), (20., 0., 70.))
    for name, y in (('Left', -150), ('Right', 150)):
        add(t, name, CUBE, (0, y, 50), mat=BRICK)
        add(t, name + '_top', CUBE, (50, y + 50, 100), mat=BRICK)
        t.do(f'attach {name}_top {name}')
    t.settle(60).do('select Right Right_top', 'gizmo rotate', 'axis z')
    t.hold(.8)
    t.play(1.4, lambda q, _: t.put('Right', rot=(0, mix(0, -60, q), 0)))
    t.do('gizmo scale', 'axis all')
    t.play(1.3, lambda q, _: t.put('Right', (0, 150, 50 * mix(1, .6, q)), scale=(mix(1, .6, q),) * 3))
    t.do('axis none', 'select -')
    t.hold(1.2)
    for name in ('Left', 'Right'):
        t.do(f'mat {name} 0 {STEEL}', f'mat {name}_top 0 {STEEL}')
    t.settle(12)
    t.hold(1.8)
    t.do('select Right Right_top')
    t.hold(.5)
    for part in ('Right', 'Right_top'):
        t.do(f'mat {part} 0 {GOLD}')
    t.settle(12)
    t.hold(1.8)


def slots(t):         # 36, 37: one slot for both parts, or one each
    bare(t, (-470., -20., 230.), (20., 0., 70.))
    for name, y in (('One', -150), ('Two', 150)):
        add(t, name, CUBE, (0, y, 50), mat=BRICK)
        add(t, name + '_top', CUBE, (50, y + 50, 100), mat=BRICK if name == 'One' else WOOD)
        t.do(f'attach {name}_top {name}')
    t.settle(60)
    t.hold(1.)
    t.do(f'mat One 0 {STEEL}', f'mat One_top 0 {STEEL}').settle(12)
    t.hold(1.4)
    t.do(f'mat Two 0 {STEEL}').settle(12)
    t.hold(1.8)


def plane(t):         # 39, 40: a floor without thickness
    bare(t, (-760., -520., 430.), (0., 0., 20.))
    t.do('hide Floor 1')
    add(t, 'Plane', PLANE, (0, 0, 0))
    t.do(f'mesh Table {TABLE} 0 0 1', f'mesh Chair_A {CHAIR} 0 -117 1 0 90 0', f'mesh Chair_B {CHAIR} 0 117 1 0 -90 0').settle(60).do('select Plane', 'gizmo scale')
    t.hold(1.)
    t.play(2., lambda q, _: t.put('Plane', scale=(mix(1, 10, q), mix(1, 10, q), 1)))
    t.hold(1.2)
    t.do('mat Plane 0 ' + GRASS, 'gizmo none', 'select -').settle(30)
    t.hold(1.8)
    a, b = (-760., -520., 430.), (-560., -380., -260.)
    t.play(2.2, lambda q, _: t.cam(mix(a, b, q), mix((0., 0., 20.), (0., 0., 30.), q)))
    t.hold(1.4)


def shapes(t):        # 41, 42: sphere, cylinder, cone
    bare(t, (-560., -40., 250.), (0., 0., 80.))
    add(t, 'Sphere', BALL, (0, -190, 50), mat=GOLD)
    add(t, 'Cylinder', TUBE, (0, 0, 50), mat=BRICK)
    add(t, 'Cone', CONE, (0, 190, 50), mat=WOOD)
    t.settle(50).do('gizmo scale', 'select Sphere', 'axis z')
    t.hold(.8)
    for name, y, end in (('Sphere', -190, .45), ('Cylinder', 0, 2.1), ('Cone', 190, 2.)):
        t.do('select ' + name)
        t.play(1.3, lambda q, _: t.put(name, (0, y, 50 * mix(1, end, q)), scale=(1, 1, mix(1, end, q))))
        t.hold(.3)
    t.do('axis none')
    t.hold(.8)
    t.do('select Sphere', 'gizmo move', 'axis x')
    t.hold(.4)
    t.play(1.6, lambda q, _: t.put('Sphere', (mix(0, -150, q), -190, 22.5)))
    t.do('axis none')
    t.hold(1.6)


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

RED, SAND, SLATE, LEAF, NIGHT = (.55, .05, .04), (.72, .62, .42), (.28, .33, .4), (.1, .36, .14), (.02, .02, .025)


def game(t):          # 3, 4: the title (0-179), the play (180-629, the boss is gone from 540), the ending (630-809); one body, three views
    from gait import length
    from takes_5_3 import act, person, place
    bare(t, (330., 150., 150.), (0., 95., 92.))
    t.do('cmd r.TSR.ShadingRejection.Flickering 0')
    person(t)
    boss = (560., 0., 110.)
    parts = [('Boss', BALL, (0, 0, 0), (0, 0, 0), (1.9, 1.9, 1.9), RED), ('Horn_a', CONE, (0, -48, 100), (0, 0, 22), (.38, .38, .8), SAND), ('Horn_b', CONE, (0, 48, 100), (0, 0, -22), (.38, .38, .8), SAND),
             ('Eye_a', BALL, (-84, -34, 26), (0, 0, 0), (.26, .26, .26), (.95, .95, .9)), ('Eye_b', BALL, (-84, 34, 26), (0, 0, 0), (.26, .26, .26), (.95, .95, .9)),
             ('Pupil_a', BALL, (-95, -34, 26), (0, 0, 0), (.12, .12, .12), NIGHT), ('Pupil_b', BALL, (-95, 34, 26), (0, 0, 0), (.12, .12, .12), NIGHT)]

    def monster(size, lift=0.):
        for name, _, loc, rot, scale, _ in parts:
            t.put(name, tuple(b + v * size for b, v in zip((boss[0], boss[1], boss[2] * max(size, .3) + lift), loc)), rot, tuple(max(.001, v * size) for v in scale))
    for name, m, loc, rot, scale, color in parts:
        add(t, name, m, loc, rot, scale, color=color)
    for i in range(3):
        add(t, f'Shot_{i}', BALL, (0, 0, -300), scale=(.13, .13, .13), color=(1., .6, .05))
    for i, (x, y, h) in enumerate(((-150, -420, 1.8), (120, -520, 2.6), (380, -470, 2.), (640, -540, 3.), (860, -420, 2.2))):
        add(t, f'Tree_{i}', CONE, (x, y, 50 * h), scale=(1.5, 1.5, h), color=LEAF)
    monster(.001)
    act(t, 'idle', 0.)
    t.settle(60)
    for i in range(180):
        act(t, 'idle', i / 60)
        t.frame()
    t.cam((300., 900., 230.), (270., 0., 95.), fov=52.)
    monster(1.)
    t.settle(24)
    for i in range(450):
        act(t, 'walk', (i / 60) % length('walk'))
        x = -40. + 90. * smooth(i / 449)
        place(t, x)
        size = 1.
        for k in range(12):
            born = 30 + 27 * k
            q = (i - born) / 22
            if 0 <= q < 1:
                t.put(f'Shot_{k % 3}', (mix(x + 62, boss[0] - 90, q), 0., 138. - 14 * q))
            elif 0 <= i - born - 22 < 5:
                t.put(f'Shot_{k % 3}', (0., 0., -300.))
            if 0 <= i - born - 22 < 10:
                size = 1. - .07 * math.sin(math.pi * (i - born - 22) / 10)
        if i >= 350:
            size = max(.001, 1. - smooth(min(1., (i - 350) / 28)))
        monster(size, 7 * math.sin(i / 14) if i < 350 else 0.)
        t.frame()
    place(t, 0.)
    t.cam((330., 150., 150.), (0., 95., 92.), fov=90.)
    act(t, 'idle', 0.)
    t.settle(24)
    for i in range(180):
        act(t, 'idle', i / 60)
        t.frame()


def light(t):         # 8, 9: the sun off (60-), a point light (180-), a spot light instead (330-)
    room(t, 'TAB', (-470., -250., 260.), (0., 20., 70.))
    t.hold(1.)
    t.do('hide DirectionalLight 1').settle(24)
    t.hold(2.)
    lamp, spot_ = 'Lamp.PointLightComponent.', 'Spot.SpotLightComponent.'
    t.do('actor Lamp /Script/Engine.PointLight 0 0 190', f'set {lamp}IntensityUnits Unitless', f'set {lamp}Intensity 9000', f'set {lamp}AttenuationRadius 700', f'set {lamp}LightColor (R=255,G=236,B=205,A=255)', 'show BillboardSprites 1', 'select -').settle(24)
    t.hold(2.5)
    t.do(f'set {lamp}Intensity 0', 'hide Lamp 1', 'actor Spot /Script/Engine.SpotLight -40 117 330', f'set {spot_}IntensityUnits Unitless', f'set {spot_}Intensity 26000', f'set {spot_}AttenuationRadius 900',
         f'set {spot_}InnerConeAngle 14', f'set {spot_}OuterConeAngle 22', f'set {spot_}LightColor (R=255,G=236,B=205,A=255)', 'select -').put('Spot', (-40., 117., 330.), (-83., 0., 0.)).settle(24)
    t.hold(2.5)


def sky(t):           # 12: the fog off (60-), on again (180-), the atmosphere off (240-), everything back (390-)
    room(t, 'TAB', (-560., -230., 170.), (0., 0., 130.))
    t.hold(1.)
    for line, seconds in (('hide ExponentialHeightFog 1', 2.), ('hide ExponentialHeightFog 0', 1.), ('hide SkyAtmosphere 1', 2.5), ('hide SkyAtmosphere 0', 1.)):
        t.do(line).settle(30)
        t.hold(seconds)


def only(t):          # 21: with W the handles (0-59), with Q none (60-), another thing is picked (150-), and the first again (210-)
    room(t, 'TB', (-380., -160., 210.), (-10., 60., 45.))
    t.do('select Chair_B', 'gizmo move').settle(20)
    t.hold(1.)
    t.do('gizmo none').settle(8)
    t.hold(1.5)
    for name in ('Table', 'Chair_B'):
        t.do('select ' + name).settle(8)
        t.hold(1.)


def six(t):           # 22: up and down (30-125), left and right (140-235), forward and back (250-345)
    bare(t, (-420., -250., 260.), (0., 0., 110.))
    add(t, 'Cube', CUBE, (0, 0, 120))
    t.settle(40).do('select Cube', 'gizmo move')
    t.hold(.5)
    for axis, k in (('z', 2), ('y', 1), ('x', 0)):
        t.do('axis ' + axis)
        t.play(1.6, lambda q, _: t.put('Cube', tuple((0., 0., 120.)[n] + (70 * math.sin(2 * math.pi * q) if n == k else 0.) for n in range(3))), linear)
        t.do('axis none')
        t.hold(.24)
    t.hold(.6)


def same(t):          # 39: plain (0-47), one metal on both (48-), then four shapes and three materials (168-)
    bare(t, (-430., -30., 190.), (0., 0., 52.))
    add(t, 'Ball', BALL, (0, -95, 50))
    add(t, 'Box', CUBE, (0, 95, 50), (0, 20, 0))
    t.settle(50)
    t.hold(.8)
    t.do(f'mat Ball 0 {STEEL}', f'mat Box 0 {STEEL}').settle(16)
    t.hold(2.)
    add(t, 'Tube', TUBE, (20, -280, 50), mat=WOOD)
    add(t, 'Cone', CONE, (20, 280, 50), mat=BRICK)
    t.settle(24)
    t.hold(.7)
    names, mats = ('Tube', 'Ball', 'Box', 'Cone'), (WOOD, STEEL, BRICK, GOLD)
    for turn in range(1, 5):
        t.do(*(f'mat {n} 0 {mats[(i + turn) % 4]}' for i, n in enumerate(names))).settle(12)
        t.hold(.7)


def castle_parts():
    """name, mesh, place, scale, kind; a yard of 6 m with a gate in front."""
    out = [('Wall_l', CUBE, (-300, -215, 110), (.5, 2.3, 2.2), 'wall'), ('Wall_r', CUBE, (-300, 215, 110), (.5, 2.3, 2.2), 'wall'), ('Arch', CUBE, (-300, 0, 260), (.6, 2.2, .8), 'wall'),
           ('Side_l', CUBE, (0, -330, 110), (5.6, .5, 2.2), 'wall'), ('Side_r', CUBE, (0, 330, 110), (5.6, .5, 2.2), 'wall'), ('Back', CUBE, (300, 0, 110), (.5, 6.2, 2.2), 'wall')]
    corners = [(-300, -330), (-300, 330), (300, -330), (300, 330)]
    out += [(f'Tower_{i}', TUBE, (x, y, 170), (1.5, 1.5, 3.4), 'tower') for i, (x, y) in enumerate(corners)]
    out += [(f'Roof_{i}', CONE, (x, y, 415), (2., 2., 1.5), 'roof') for i, (x, y) in enumerate(corners)]
    return out + [('Keep', CUBE, (120, 0, 190), (2.2, 2.6, 3.8), 'tower'), ('Keep_top', CONE, (120, 0, 465), (3.2, 3.2, 1.7), 'roof')]


def castle(t):        # 59: walls (30-137), towers (138-227), roofs (228-317), seen from around (360-)
    eye, look = (-980., -560., 560.), (0., 0., 130.)
    bare(t, eye, look, fov=70.)
    parts = castle_parts()
    for name, m, loc, scale, kind in parts:
        add(t, name, m, (loc[0], loc[1], -900), scale=scale)
    t.settle(60)
    t.hold(.5)
    for kind in ('wall', 'tower', 'roof'):
        for name, m, loc, scale, k in parts:
            if k == kind:
                t.play(.3, lambda q, _: t.put(name, (loc[0], loc[1], loc[2] + 160 * (1 - q)), scale=tuple(v * (.5 + .5 * q) for v in scale)))
    t.hold(.7)
    r, a0 = math.hypot(eye[0], eye[1]), math.atan2(eye[1], eye[0])
    t.play(3., lambda q, _: t.cam((r * math.cos(a0 + .7 * q), r * math.sin(a0 + .7 * q), 560.), look))
    t.hold(1.)


def block(t):         # 60: a body walks through the plain gate (0-269), then real surfaces and models are put in (270-)
    from gait import length
    from takes_5_3 import act, person, place
    bare(t, (-1180., -430., 300.), (-120., 0., 130.), fov=60.)
    t.do('cmd r.TSR.ShadingRejection.Flickering 0')
    parts = castle_parts()
    for name, m, loc, scale, kind in parts:
        add(t, name, m, loc, scale=scale)
    for i, y in enumerate((-190, 190)):
        add(t, f'Stand_{i}', CUBE, (-470, y, 60), scale=(.6, .6, 1.2))
    person(t, x=-820.)
    act(t, 'walk', 0.)
    t.settle(60)
    for i in range(270):
        act(t, 'walk', (i / 60) % length('walk'))
        place(t, -820. + 178. * i / 60)
        t.frame()
    place(t, -820., y=9000.)
    for kind, stuff in (('wall', BRICK), ('tower', BRICK), ('roof', WOOD)):
        t.do(*(f'mat {name} 0 {stuff}' for name, _, _, _, k in parts if k == kind)).settle(12)
        t.hold(.5)
    t.do('hide Stand_0 1', 'hide Stand_1 1', *(f'mesh Statue_{i} /Game/StarterContent/Props/SM_Rock.SM_Rock -470 {y} 0 0 {40 + 130 * i} 0 .8 .8 .8' for i, y in enumerate((-190, 190))),
         *(f'mesh Bush_{i} /Game/StarterContent/Props/SM_Bush.SM_Bush {x} {y} 0' for i, (x, y) in enumerate(((-420, -330), (-430, 340), (-640, -300), (-660, 330))))).settle(30)
    t.hold(2.2)


def undo(t):          # 58: three moves (0-161), undone one by one (162-), a copy with Ctrl D (276-), deleted again (390-)
    bare(t, (-430., -200., 230.), (0., 20., 45.))
    add(t, 'Cube', CUBE, (0, -80, 50), mat=WOOD)
    add(t, 'Cube2', CUBE, (0, -80, -900), mat=WOOD)
    t.settle(50).do('select Cube', 'gizmo move')
    t.hold(.5)
    steps = [((0, -80, 50), (0, 0, 0)), ((0, 60, 50), (0, 0, 0)), ((0, 60, 130), (0, 0, 0)), ((0, 60, 130), (28, 35, 0))]
    for a, b in zip(steps, steps[1:]):
        t.play(.6, lambda q, _: t.put('Cube', mix(a[0], b[0], q), mix(a[1], b[1], q)))
        t.hold(.133)
    for at, rot in reversed(steps[:-1]):
        t.put('Cube', at, rot)
        t.hold(.633)
    t.put('Cube2', (0, -80, 50)).do('select Cube2').settle(8)
    t.hold(.4)
    t.play(.9, lambda q, _: t.put('Cube2', (0, mix(-80, 90, q), 50)))
    t.hold(.6)
    t.put('Cube2', (0, 90, -900)).do('select -').settle(8)
    t.hold(1.)


TAKES = {'2.1-undo': undo, '2.1-game': game, '2.1-light': light, '2.1-sky': sky, '2.1-only': only, '2.1-six': six, '2.1-same': same, '2.1-castle': castle, '2.1-block': block,
         '2.1-ten': ten, '2.1-actors': actors, '2.1-empty': empty, '2.1-three': three, '2.1-mesh': mesh, '2.1-drop': drop, '2.1-depth': depth, '2.1-handles': handles,
         '2.1-ninety': ninety, '2.1-car': car, '2.1-trs': trs, '2.1-xyz': xyz, '2.1-floor': floor, '2.1-feet': feet, '2.1-swap': swap, '2.1-dress': dress, '2.1-pair': pair,
         '2.1-ball': ball, '2.1-two': two, '2.1-origin': origin, '2.1-lid': lid, '2.1-copies': copies, '2.1-slots': slots, '2.1-plane': plane, '2.1-shapes': shapes}
FILL = {f'2.1-{n}': {} for n in 'actors three mesh handles car trs xyz swap dress pair ball two lid copies slots shapes'.split()}
