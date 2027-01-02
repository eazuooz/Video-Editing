"""Lesson 1.2: the camera moves, or the chair moves. Same level, names and places as the captures 1.2-05 and 1.2-32."""
import math
from film import aim, mix, smooth, wide

ROOM = 'map /Engine/Maps/Templates/Template_Default'
CHAIR = '/Game/StarterContent/Props/SM_Chair.SM_Chair'
TABLE = '/Game/StarterContent/Props/SM_TableRound.SM_TableRound'
CUBE = '/Engine/BasicShapes/Cube.Cube'
A, B, T = (0., -117., 0.), (0., 117., 0.), (0., 0., 0.)
HOME = (-430., -190., 190.), (0., 0., 55.)          # the usual view: eye, target
SUN = 'rot DirectionalLight -42 62 0'               # from behind the usual camera, a little to its left


def linear(q):
    return q


def room(t, show='AB', eye=HOME[0], target=HOME[1], settle=60):
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0')
    if 'T' in show or 'A' in show or 'B' in show:
        t.do(f'mesh Table {TABLE} {T[0]} {T[1]} {T[2]}').put('Table', T)
    if 'A' in show:
        t.do(f'mesh Chair_A {CHAIR} {A[0]} {A[1]} {A[2]} 0 90 0').put('Chair_A', A, (0, 90, 0))
    if 'B' in show:
        t.do(f'mesh Chair_B {CHAIR} {B[0]} {B[1]} {B[2]} 0 -90 0').put('Chair_B', B, (0, -90, 0))
    t.do('select -', 'gizmo none', 'view lit')
    t.cam(eye, target).settle(settle)


def path(t, a, b, seconds, target=None, target_b=None, turn=None, ease=smooth):
    t.play(seconds, lambda q, s: t.cam(mix(a, b, q), mix(target, target_b or target, q) if target else None, turn), ease)


def zoom(t):          # 1: the chair grows on screen
    room(t)
    look = (B[0], B[1], 50.)
    far, near = (-640., -330., 235.), (-190., 5., 110.)
    t.cam(far, look).settle(20)
    t.hold(1.)
    path(t, far, near, 2.4, look)
    t.hold(1.)


def wheel(t):         # 32: five notches forward, three back, three forward
    room(t)
    look = (B[0], B[1], 50.)
    far = (-560., -270., 215.)
    turn = aim(far, look)
    d = [math.cos(math.radians(turn[0])) * math.cos(math.radians(turn[1])), math.cos(math.radians(turn[0])) * math.sin(math.radians(turn[1])), math.sin(math.radians(turn[0]))]
    t.do('select Chair_B').cam(far, turn=turn).settle(20)
    t.hold(.6)
    at = 0.
    for step in [72.] * 5 + [0.] + [-72.] * 3 + [0.] + [72.] * 3:
        a, b = at, at + step
        t.play(.34, lambda q, s: t.cam([p + v * mix(a, b, q) for p, v in zip(far, d)], turn=turn))
        t.hold(.12)
        at = b
    t.hold(.6)


def look(t):          # 33: turning on the spot
    room(t)
    eye, target = (-330., -40., 150.), (-20., 40., 55.)
    p, y, _ = aim(eye, target)
    t.cam(eye, turn=(p, y, 0)).settle(20)
    t.hold(.8)
    for a, b, s in ((0, 78, 2.2), (78, 78, .7), (78, -34, 2.6), (-34, 0, 1.)):
        t.play(s, lambda q, _: t.cam(eye, turn=(p, y + mix(a, b, q), 0)))
    t.hold(.5)


def pan(t):           # 34: sliding without turning
    room(t)
    eye, target = (-400., -120., 150.), (-20., 20., 55.)
    turn = aim(eye, target)
    r = -math.sin(math.radians(turn[1])), math.cos(math.radians(turn[1]))
    t.cam(eye, turn=turn).settle(20)
    t.hold(.8)
    for a, b, s in (((0, 0), (170, 0), 1.8), ((170, 0), (170, 70), 1.), ((170, 70), (-60, 70), 2.), ((-60, 70), (0, 0), 1.2)):
        def go(q, _):
            side, up = mix(a, b, q)
            t.cam((eye[0] + r[0] * side, eye[1] + r[1] * side, eye[2] + up), turn=turn)
        t.play(s, go)
    t.hold(.5)


def walk(t):          # 35: W, D, E, Q one after another
    room(t)
    eye, target = (-560., -60., 160.), (-20., 0., 70.)
    _, y, _ = aim(eye, target)
    turn = (-7., y, 0.)
    f, r = (math.cos(math.radians(y)), math.sin(math.radians(y))), (-math.sin(math.radians(y)), math.cos(math.radians(y)))
    t.cam(eye, turn=turn).settle(20)
    t.hold(.6)
    at = [0., 0., 0.]
    for move, s in (((190, 0, 0), 1.3), ((0, 110, 0), 1.), ((-120, 0, 0), .9), ((0, -110, 0), 1.), ((0, 0, 90), 1.), ((0, 0, -90), 1.)):
        a, b = tuple(at), tuple(p + m for p, m in zip(at, move))
        def go(q, _):
            w, d, e = mix(a, b, q)
            t.cam((eye[0] + f[0] * w + r[0] * d, eye[1] + f[1] * w + r[1] * d, eye[2] + e), turn=turn)
        t.play(s, go, lambda q: smooth(q) * .5 + q * .5)
        t.hold(.2)
        at = list(b)
    t.hold(.4)


def fov(t):           # 36: the camera stays, the angle of view changes
    room(t)
    eye, target = (-420., -150., 165.), (-20., 40., 60.)
    t.cam(eye, target, fov=90).settle(20)
    t.hold(.8)
    for a, b, s in ((90, 42, 1.8), (42, 42, .8), (42, 118, 2.2), (118, 118, .6), (118, 90, .9)):
        t.play(s, lambda q, _: t.cam(eye, target, fov=mix(a, b, q)))
    t.hold(.4)


def find(t):          # 31: F brings the selected chair to the middle
    room(t)
    lost, gaze = (-330., 60., 170.), (-700., 480., 60.)
    eye, target = (-215., -30., 135.), (B[0], B[1], 48.)
    a, b = aim(lost, gaze), aim(eye, target)
    t.cam(lost, turn=a).settle(20)
    t.hold(.8)
    t.do('select Chair_B')
    t.hold(1.)
    turn_by = (b[1] - a[1] + 180) % 360 - 180
    t.play(.75, lambda q, _: t.cam(mix(lost, eye, q), turn=(mix(a[0], b[0], q), a[1] + turn_by * q, 0)))
    t.hold(1.4)


def modes(t):         # 18-23: one camera, six ways of drawing (90 frames each)
    room(t, eye=(-330., -150., 165.), target=(-10., 5., 52.))
    for mode in ('lit', 'unlit', 'wireframe', 'detail', 'reflections', 'collision'):
        t.do('view ' + mode).settle(24)
        t.gain = 2. if mode == 'wireframe' else 1.
        t.hold(1.5)
    t.do('view lit')


def pick(t):          # 24: icons and grid on, then off; the chairs stay
    room(t, eye=(-430., -190., 230.), target=(-20., 0., 60.))
    t.do('show BillboardSprites 1', 'show Grid 1').settle(20)
    t.hold(1.)
    t.do('show BillboardSprites 0', 'show Grid 0').settle(4)
    t.hold(1.)


def move(t):          # 25: W, then the blue arrow
    room(t, eye=(-360., -170., 180.), target=(-20., 0., 65.))
    t.do('select Table')
    t.hold(.8)
    t.do('gizmo move')
    t.hold(1.)
    t.do('axis z')
    for a, b, s in ((0, 62, 1.5), (62, 62, .4), (62, 0, 1.3)):
        t.play(s, lambda q, _: t.put('Table', (T[0], T[1], mix(a, b, q))))
    t.do('axis none')
    t.hold(.6)


def turn(t):          # 26: E, then R
    room(t, eye=(-285., -60., 150.), target=(B[0], B[1] - 12, 50.))
    t.do('select Chair_B', 'gizmo rotate')
    t.hold(.9)
    t.do('axis z')
    for a, b, s in ((-90, -205, 1.7), (-205, -205, .3), (-205, -90, 1.2)):
        t.play(s, lambda q, _: t.put('Chair_B', rot=(0, mix(a, b, q), 0)))
    t.do('axis none')
    t.hold(.4)
    t.do('gizmo scale')
    t.hold(.9)
    t.do('axis all')
    for a, b, s in ((1, 1.6, 1.3), (1.6, 1.6, .3), (1.6, 1, 1.1)):
        t.play(s, lambda q, _: t.put('Chair_B', scale=(mix(a, b, q),) * 3))
    t.do('axis none')
    t.hold(.5)


def axes(t):          # 27, 28: world arrows, local arrows, then a pull along each
    room(t, eye=(-250., -150., 330.), target=(-20., 40., 20.))
    start, yaw = (-150., 150., 0.), -48.
    t.put('Chair_B', start, (0, yaw, 0)).do('select Chair_B', 'space world', 'gizmo move')
    t.cam((-420., 60., 330.), (-110., 85., 20.)).settle(20)
    t.hold(1.5)                                   # 0-89 world
    t.do('space local')
    t.hold(1.5)                                   # 90-179 local
    t.do('axis x')
    d = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for a, b, s in ((0, 85, 1.4), (85, 85, .4), (85, 0, 1.)):          # 180-347
        t.play(s, lambda q, _: t.put('Chair_B', (start[0] + d[0] * mix(a, b, q), start[1] + d[1] * mix(a, b, q), 0)))
    t.do('axis none', 'space world')
    t.hold(.8)                                    # 348-395
    t.do('axis x')
    for a, b, s in ((0, 85, 1.4), (85, 85, .4), (85, 0, 1.)):          # 396-563
        t.play(s, lambda q, _: t.put('Chair_B', (start[0] + mix(a, b, q), start[1], 0)))
    t.do('axis none', 'space world')
    t.hold(.5)


def snap(t):          # 29: 10 cm steps, then 15 degree steps
    room(t, eye=(-330., -70., 215.), target=(-60., 75., 35.))
    t.do('select Chair_B', 'gizmo move').settle(10)
    t.hold(.7)
    t.do('axis x')
    for i in range(1, 7):
        t.put('Chair_B', (-10. * i, 117., 0.))
        t.hold(.38)
    t.do('axis none')
    t.hold(.5)
    t.do('gizmo rotate')
    t.hold(.6)
    t.do('axis z')
    for i in range(1, 7):
        t.put('Chair_B', rot=(0, -90. - 15 * i, 0))
        t.hold(.38)
    t.do('axis none')
    t.hold(.7)


def near(t):          # 16: a near chair and a far one, then the far one scaled up, then from the side
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0')
    p, q0 = (-250., -45., 0.), (170., 75., 0.)
    t.do(f'mesh Near {CHAIR} {p[0]} {p[1]} 0 0 180 0', f'mesh Far {CHAIR} {q0[0]} {q0[1]} 0 0 180 0').put('Near', p, (0, 180, 0)).put('Far', q0, (0, 180, 0))
    t.do('select -', 'gizmo none', 'view lit')
    eye, target = (-470., 0., 75.), (0., 12., 48.)
    t.cam(eye, target).settle(60)
    t.hold(1.5)
    t.play(1.6, lambda q, _: t.put('Far', scale=(mix(1, 2.55, q),) * 3))
    t.hold(.8)
    side, side_to = (-40., -520., 150.), (-40., 10., 70.)
    ring = lambda q: (mix(eye[0], side[0], q), mix(eye[1], side[1], q) - 60 * math.sin(math.pi * q), mix(eye[2], side[2], q))
    t.play(2.2, lambda q, _: t.cam(ring(q), mix(target, side_to, q)))
    t.hold(1.2)


def flat(t):          # 17: the same two chairs, seen without perspective
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0')
    t.do(f'mesh Near {CHAIR} -250 -90 0 0 180 0', f'mesh Far {CHAIR} 170 90 0 0 180 0')
    t.do('select -', 'gizmo none', 'view lit').cam((-520., 0., 75.), (0., 0., 48.)).settle(60)
    t.hold(1.)
    t.do(f'ortho right {wide(780)} -40 0 60', 'view lit').settle(20)
    t.hold(1.)
    t.do(f'ortho top {wide(1250)} -40 0 900', 'view lit').settle(20)
    t.hold(1.)
    t.do('ortho persp', 'view lit')


def lift(view):       # 15: the same lift from above and from the side
    def film(t):
        room(t)
        t.do('select Chair_B', 'gizmo none', 'ortho ' + view, 'view lit').settle(20)
        t.hold(.8)
        for a, b, s in ((0, 75, 2.), (75, 75, 1.4), (75, 0, 1.2)):
            t.play(s, lambda q, _: t.put('Chair_B', (B[0], B[1], mix(a, b, q))))
        t.hold(.4)
        t.do('ortho persp', 'view lit')
    return film


def played(t):        # 41: pushed while playing, back in place after stopping
    room(t, eye=(-400., -120., 185.), target=(-10., 30., 55.))
    t.hold(.6)
    b = (150., 235., 0.)
    t.play(1.5, lambda q, _: t.put('Chair_B', mix(B, b, q), (0, -90 + 70 * q, 0)), lambda q: 1 - (1 - q) ** 3)
    t.hold(1.)
    t.put('Chair_B', B, (0, -90, 0))
    t.hold(1.)


def cube(t):          # 43, 44: X stays while the camera moves, and changes with the red arrow
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0')
    t.do(f'mesh Cube {CUBE} 0 0 50').put('Cube', (0, 0, 50))
    t.do('select Cube', 'space world', 'gizmo move', 'view lit')
    look = (60., 0., 50.)
    eye, close = (-120., -430., 235.), (0., -250., 165.)
    t.cam(eye, look).settle(60)
    t.hold(.8)
    path(t, eye, close, 1.5, look)
    path(t, close, eye, 1.5, look)
    t.hold(.6)
    t.do('axis x')
    for a, b, s in ((0, 150, 1.8), (150, 150, 1.)):
        t.play(s, lambda q, _: t.put('Cube', (mix(a, b, q), 0, 50)))
    t.do('axis none')
    t.hold(.4)


def alone(t):         # 12: the original in the drawer
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0', f'mesh One {CHAIR} 0 0 0 0 215 0', 'select -', 'gizmo none', 'view lit')
    t.cam((-190., -20., 115.), (0., 0., 48.)).settle(60)
    t.hold(.6)


def hidden(t):        # 8: picked by its name while the chair hides it
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0', f'mesh Chair_A {CHAIR} 0 0 0 0 0 0', f'mesh Table {TABLE} 190 0 0',
         'mesh Statue /Game/StarterContent/Props/SM_Statue.SM_Statue 12 0 44 0 0 0 0.55 0.55 0.55', 'mat Statue 0 /Game/StarterContent/Materials/M_Metal_Gold.M_Metal_Gold', 'select -', 'gizmo none', 'view lit')
    r, h, target = 285., 105., (20., 0., 62.)
    ring = lambda a: (20 - r * math.cos(math.radians(a)), -r * math.sin(math.radians(a)), h)
    t.cam(ring(0), target).settle(60)
    t.hold(1.)
    t.do('select Statue', 'gizmo move')          # its arrows show in front of the chair
    t.hold(1.4)
    t.play(2.2, lambda q, _: t.cam(ring(105 * q), target))
    t.hold(1.)


def village(t):       # 4, 5: three candidates, one is used
    t.do('map /Game/StarterContent/Maps/StarterMap', 'show BillboardSprites 0', 'show Grid 0', 'select -', 'gizmo none', 'view lit')
    for eye, target in (((1500., -1500., 900.), (0., -200., 100.)), ((-1700., -1500., 700.), (0., 0., 150.)), ((900., 0., 250.), (0., 0., 150.))):
        t.cam(eye, target).settle(60)
        t.hold(.25)


def cave(t):          # 4, 5
    t.do(ROOM, 'show BillboardSprites 0', 'show Grid 0', 'select -', 'gizmo none', 'view lit',
         'set DirectionalLight.DirectionalLightComponent.Intensity 0', 'set SkyLight.SkyLightComponent.Intensity 0.05')
    rock = '/Game/StarterContent/Props/SM_Rock.SM_Rock'
    for i, (x, y, z, yaw, s) in enumerate(((430, -330, -40, 20, 2.6), (430, 340, -40, 140, 2.6), (800, 0, -60, 250, 3.6), (120, -400, -40, 80, 2.6), (120, 400, -40, 300, 2.6),
                                           (560, -150, 330, 200, 2.8), (560, 190, 340, 30, 2.8), (240, 0, 420, 110, 3.), (-60, -300, 380, 10, 2.8), (-60, 300, 390, 170, 2.8))):
        t.do(f'mesh Rock{i} {rock} {x} {y} {z} 0 {yaw} {(i * 37) % 60 - 30} {s} {s} {s}')
    t.do('actor Glow /Script/Engine.PointLight 260 -60 150', 'set Glow.PointLightComponent.IntensityUnits Unitless', 'set Glow.PointLightComponent.Intensity 14000', 'set Glow.PointLightComponent.LightColor (R=255,G=150,B=70,A=255)',
         'set Glow.PointLightComponent.AttenuationRadius 1600')
    t.cam((-260., 0., 130.), (420., 0., 130.)).settle(90)
    t.hold(.6)


def redlight(t):      # the Add button: a point light (60-), made red (132-), then the sun hidden with the eye in the outliner (240-), and shown again (372-)
    room(t, eye=(-400., -160., 190.), target=(0., 0., 55.))
    t.hold(1.)
    lamp = 'Lamp.PointLightComponent.'
    t.do('actor Lamp /Script/Engine.PointLight 0 0 170', f'set {lamp}IntensityUnits Unitless', f'set {lamp}Intensity 12000', f'set {lamp}AttenuationRadius 800',
         f'set {lamp}LightColor (R=255,G=255,B=255,A=255)', 'show BillboardSprites 1', 'select -').settle(24)
    t.hold(1.2)
    t.do(f'set {lamp}LightColor (R=255,G=40,B=30,A=255)').settle(24)
    t.hold(1.8)
    t.do('hide DirectionalLight 1').settle(24)
    t.hold(2.2)
    t.do('hide DirectionalLight 0').settle(24)
    t.hold(1.)


def kinds(t):         # the Show menu: static meshes off (60-) and on (150-), then collision shapes drawn (210-) and off (300-)
    room(t, eye=(-400., -160., 190.), target=(0., 0., 55.))
    t.hold(1.)
    for line, seconds in (('show StaticMeshes 0', 1.5), ('show StaticMeshes 1', 1.), ('show Collision 1', 1.5), ('show Collision 0', .5)):
        t.do(line).settle(12)
        t.hold(seconds)


def gameview(t):      # G: icons, grid and the arrows of the selected chair (0-89) are not drawn in game view (90-), and come back (180-)
    room(t, eye=(-430., -190., 230.), target=(-20., 0., 60.))
    t.do('show BillboardSprites 1', 'show Grid 1', 'select Chair_B', 'gizmo move').settle(24)
    t.hold(1.5)
    t.do('game 1').settle(8)
    t.hold(1.5)
    t.do('game 0', 'select Chair_B', 'gizmo move').settle(8)
    t.hold(1.)


def angles(t):        # 15: one chair from the front (0-71), round to its side (72-143), held (144-233), then slowly on (234-)
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0', f'mesh One {CHAIR} 0 0 0 0 180 0', 'select -', 'gizmo none', 'view lit')
    ring = lambda a: (-235 * math.cos(math.radians(a)), -235 * math.sin(math.radians(a)), 95.)
    look = (0., 0., 50.)
    t.cam(ring(0), look).settle(60)
    t.hold(1.2)
    t.play(1.2, lambda q, _: t.cam(ring(90 * q), look))
    t.hold(1.5)
    t.play(2.6, lambda q, _: t.cam(ring(90 - 50 * q), look))
    t.hold(.5)


TILE = '/Game/StarterContent/Materials/M_Ceramic_Tile_Checker.M_Ceramic_Tile_Checker'


def tiles(t):         # 41: four 1 m tiles by eye (0-251) leave gaps; with the move snap at 100 they meet (252-)
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0')
    first = [(0., -150., 9.), (6., -43., 9.), (-9., 66., 9.), (5., 158., 9.)]
    for i, at in enumerate(first):
        t.do(f'mesh Tile_{i} {CUBE} {at[0]} {at[1]} {at[2]} 0 0 0 1 1 0.16', f'mat Tile_{i} 0 {TILE}').put(f'Tile_{i}', at)
    t.do('select -', 'gizmo move', 'view lit')
    t.cam((-420., -60., 330.), (20., 0., 0.))
    away = lambda i: (-190., -150. + 100 * i + 20, 9.)
    for i in (1, 2, 3):
        t.put(f'Tile_{i}', away(i))
    t.settle(60)
    t.hold(.6)
    for i in (1, 2, 3):
        t.do(f'select Tile_{i}')
        t.play(.9, lambda q, _: t.put(f'Tile_{i}', mix(away(i), first[i], q)))
        t.hold(.1)
    t.do('select -')
    t.hold(.6)
    for i in (1, 2, 3):
        t.put(f'Tile_{i}', (-200., -150. + 100 * i, 9.))
    t.settle(12)
    t.hold(.4)
    for i in (1, 2, 3):
        t.do(f'select Tile_{i}')
        for x in (-100., 0.):
            t.put(f'Tile_{i}', (x, -150. + 100 * i, 9.))
            t.hold(.42)
    t.do('select -')
    t.hold(1.2)


def four(t):          # 41: the rotation snap at 90: four directions in four steps (30-)
    room(t, show='T', eye=(-330., -70., 215.), target=(-40., 75., 35.))
    t.do(f'mesh Chair_B {CHAIR} {B[0]} {B[1]} {B[2]} 0 -90 0', 'select Chair_B', 'gizmo rotate', 'axis z').put('Chair_B', B, (0, -90, 0)).settle(30)
    t.hold(.5)
    for i in range(1, 5):
        t.put('Chair_B', rot=(0, -90. - 90 * i, 0))
        t.hold(.6)


def slope(t):         # 42: surface snapping: on the floor (0-107), onto the ramp and tilted (108-)
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0')
    a = math.radians(22)
    up, out = (0., math.cos(a), math.sin(a)), (0., -math.sin(a), math.cos(a))
    foot = (0., 40., 0.)
    c = [foot[k] + 150 * up[k] - 5 * out[k] for k in range(3)]
    t.do(f'mesh Ramp {CUBE} {c[0]} {c[1]} {c[2]} 0 0 -22 2.4 3 0.1', f'mat Ramp 0 {TILE}')
    t.do(f'mesh Box {CUBE} 0 -230 25 0 0 0 0.5 0.5 0.5').put('Box', (0., -230., 25.), (0, 0, 0))
    t.do('select Box', 'gizmo move', 'view lit')
    t.cam((-600., -120., 260.), (0., 40., 45.)).settle(60)
    t.hold(.4)
    t.play(1.4, lambda q, _: t.put('Box', (0., mix(-230., 14., q), 25.)), linear)

    def climb(q, _):
        s = mix(36., 200., q)
        t.put('Box', tuple(foot[k] + s * up[k] + 25 * out[k] for k in range(3)), (0, 0, -22))
    t.play(1.6, climb, linear)
    t.hold(1.2)


def grow(t):          # 42: the scale snap at 0.25: 1 (0-59), 1.25 (60-), 1.5 (120-)
    room(t, show='T', eye=(-330., -70., 215.), target=(-40., 75., 35.))
    t.do(f'mesh Chair_B {CHAIR} {B[0]} {B[1]} {B[2]} 0 -90 0', 'select Chair_B', 'gizmo scale').put('Chair_B', B, (0, -90, 0), (1, 1, 1)).settle(30)
    for s in (1., 1.25, 1.5):
        t.put('Chair_B', scale=(s, s, s))
        t.hold(1. if s < 1.5 else 1.6)


def shot(t):          # 58: a small film: the camera moves to the door (24-203), then the door opens (204-323)
    props = '/Game/StarterContent/Props/'
    t.do(ROOM, SUN, 'show BillboardSprites 0', 'show Grid 0', f'mesh Frame {props}SM_DoorFrame.SM_DoorFrame 0 0 0', f'mesh Door {props}SM_Door.SM_Door 0 45 0').put('Door', (0., 45., 0.))
    t.do('select -', 'gizmo none', 'view lit')
    far, near, look = (-620., -330., 260.), (-330., -40., 130.), (0., 0., 105.)
    t.cam(far, look).settle(60)
    t.hold(.4)
    path(t, far, near, 3., look)
    t.play(2., lambda q, _: t.put('Door', rot=(0., 100. * q, 0.)))
    t.hold(1.)


TAKES = {'1.2-zoom': zoom, '1.2-wheel': wheel, '1.2-look': look, '1.2-pan': pan, '1.2-walk': walk, '1.2-fov': fov, '1.2-find': find,
         '1.2-modes': modes, '1.2-icons': pick, '1.2-move': move, '1.2-turn': turn, '1.2-axes': axes, '1.2-snap': snap, '1.2-near': near,
         '1.2-flat': flat, '1.2-lift-top': lift(f'top {wide(620)} 0 0 900'), '1.2-lift-side': lift(f'front {wide(620)} 0 0 90'), '1.2-played': played, '1.2-cube': cube,
         '1.2-alone': alone, '1.2-hidden': hidden, '1.2-village': village, '1.2-cave': cave,
         '1.2-redlight': redlight, '1.2-kinds': kinds, '1.2-game': gameview,
         '1.2-angles': angles, '1.2-tiles': tiles, '1.2-four': four, '1.2-slope': slope, '1.2-grow': grow, '1.2-shot': shot}
