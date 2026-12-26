"""Lesson 2.2: lights, the camera, the place where play begins, sky and fog. The room of 1.2 again."""
import math
from film import aim, mix, smooth, wide
from takes_1_2 import CHAIR, CUBE, ROOM, linear, path, room

SUN, SKY, FOG, AIR = 'DirectionalLight', 'SkyLight', 'ExponentialHeightFog', 'SkyAtmosphere'
SUNLIGHT, SKYLIGHT = SUN + '.DirectionalLightComponent.', SKY + '.SkyLightComponent.'
HAZE, SKYAIR = FOG + '.ExponentialHeightFogComponent.', AIR + '.SkyAtmosphereComponent.'
LAMP, SPOT = 'Lamp.PointLightComponent.', 'Spot.SpotLightComponent.'
START = 'PlayerStart'
PROPS = '/Game/StarterContent/Props/'
BALL = '/Engine/EngineMeshes/Sphere.Sphere'
ICONS = 'show BillboardSprites 1'


def sun(t, pitch, yaw):
    return t.put(SUN, rot=(pitch, yaw, 0))


def swing(t, *parts, ease=smooth):
    """parts: (from, to, seconds, function(value)); equal ends are a pause."""
    for a, b, s, do in parts:
        t.play(s, lambda q, _: do(mix(a, b, q)), ease)


def night(t, left=.3, moon=.16):
    """The lamp does the work; a trace of the sun, like moonlight, keeps the shapes around it readable."""
    t.do(f'set {SKYLIGHT}bRealTimeCapture False').settle(10)
    t.give(SUNLIGHT + 'Intensity', moon).give(SKYLIGHT + 'Intensity', left)
    return t.do('show Atmosphere 0', 'show Fog 0')


def lamp(t, at, power=1000., radius=600., color=(255, 214, 150)):
    t.do('actor Lamp /Script/Engine.PointLight {:.1f} {:.1f} {:.1f}'.format(*at), f'set {LAMP}IntensityUnits Unitless',
         f'set {LAMP}LightColor (R={color[0]},G={color[1]},B={color[2]},A=255)')
    return t.put('Lamp', at, (0, 0, 0)).give(LAMP + 'Intensity', power).give(LAMP + 'AttenuationRadius', radius)


def spot(t, at, turn, power=30000., inner=20., outer=32., radius=1200.):
    t.do('actor Spot /Script/Engine.SpotLight {:.1f} {:.1f} {:.1f}'.format(*at), f'set {SPOT}IntensityUnits Unitless',
         f'set {SPOT}LightColor (R=255,G=236,B=205,A=255)')
    t.give(SPOT + 'OuterConeAngle', outer).give(SPOT + 'InnerConeAngle', inner)
    return t.put('Spot', at, turn).give(SPOT + 'Intensity', power).give(SPOT + 'AttenuationRadius', radius)


# --- light ---------------------------------------------------------------------------------------

def wrong(t):          # 1: the arranged view (0-149), then what play shows (150-)
    room(t)
    a, b, look = (-470., -230., 205.), (-390., -150., 180.), (0., 0., 55.)
    t.cam(a, look).settle(20)
    path(t, a, b, 2.5, look)
    t.cam((-900., 1300., 160.), turn=(-4., 118., 0.)).settle(20)
    t.hold(3.)


def cube(t):           # 3: a bright side and a dark side (0-149), then the icons of the lights (150-)
    t.do(ROOM, 'show BillboardSprites 0', 'show Grid 0', f'mesh Cube {CUBE} 0 0 50', f'loc {START} 0 3000 100', 'select -', 'gizmo none', 'view lit')
    sun(t, -38, -8).put(SUN, (-30., 95., 215.)).put(SKY, (150., 60., 215.))
    t.cam((-265., -245., 190.), (10., 10., 78.)).settle(60)
    t.hold(2.5)
    t.do(ICONS).settle(4)
    t.hold(2.)


def sunset_ready(t, pitch=-40., yaw=112.):
    room(t, eye=(-430., -120., 235.), target=(10., 40., 45.))
    t.do(f'loc {START} 0 3000 100')
    return sun(t, pitch, yaw)


def sunmove(t):        # 6: the sun's icon travels, the shadows stay
    sunset_ready(t).put(SUN, (60., -190., 175.)).do(ICONS, f'select {SUN}', 'gizmo move', f'loc {SKY} 0 3000 100').settle(20)
    t.hold(.7)
    swing(t, (-190., 230., 2.4, lambda y: t.put(SUN, (60., y, 175.))), (230., 230., .8, lambda y: None), (230., -190., 1.6, lambda y: t.put(SUN, (60., y, 175.))))
    t.hold(.5)


def sunturn(t):        # 7: the same light turned
    sunset_ready(t).put(SUN, (60., -60., 190.)).do(ICONS, f'select {SUN}', 'gizmo rotate', f'loc {SKY} 0 3000 100').settle(20)
    t.hold(.6)
    swing(t, (112., 232., 3.2, lambda y: sun(t, -40, y)), (0, 0, .7, lambda y: None), (232., 112., 2.2, lambda y: sun(t, -40, y)))
    t.hold(.4)


def sunlow(t):         # 8: low sun, long shadow; high sun, short shadow
    sunset_ready(t, -58.)
    t.settle(20).hold(.5)
    swing(t, (-58., -9., 2.8, lambda p: sun(t, p, 112)), (0, 0, .8, lambda y: None), (-9., -72., 2.6, lambda p: sun(t, p, 112)), (0, 0, .6, lambda y: None),
          (-72., -9., 2.6, lambda p: sun(t, p, 112)))
    t.hold(.8)


def sunpower(t):       # 9: only the lit side gets brighter
    t.do(ROOM, 'show BillboardSprites 0', 'show Grid 0', f'mesh Cube {CUBE} 0 0 50', 'select -', 'gizmo none', 'view lit')
    sun(t, -38, -8).give(SUNLIGHT + 'Intensity', 2.)
    t.cam((-265., -245., 190.), (10., 10., 60.)).settle(60)
    t.hold(1.)
    swing(t, (2., 9., 2.4, lambda v: t.give(SUNLIGHT + 'Intensity', v)))
    t.hold(1.4)


def shade(t):          # 10, 11: the shaded side with the sky light at 1 (0-179), 0 and 1 again
    room(t, eye=(330., -60., 130.), target=(0., 60., 52.))
    sun(t, -38, -8).give(SKYLIGHT + 'Intensity', 1.).settle(20)
    t.hold(3.)
    swing(t, (1., 0., 1.4, lambda v: t.give(SKYLIGHT + 'Intensity', v)), (0, 0, 1.2, lambda v: None), (0., 1., 1.4, lambda v: t.give(SKYLIGHT + 'Intensity', v)), (0, 0, .8, lambda v: None))
    t.do(ICONS, f'loc {START} 0 3000 100', f'loc {SUN} 0 3000 100', f'select {SKY}').put(SKY, (-60., -150., 190.), (0, 0, 0))          # 456-
    t.hold(.4)
    swing(t, (-150., 190., 1.6, lambda y: t.put(SKY, (-60., y, 190.))), (0., 180., 1.4, lambda a: t.put(SKY, rot=(0, a, 0))))
    t.hold(.6)


def point(t):          # 12: turning changes nothing (0-107), moving does (108-)
    night(room(t, eye=(-430., -150., 215.), target=(0., 0., 50.)) or t)
    lamp(t, (-90., -330., 130.), 9000., 520.).do(ICONS, 'select Lamp', 'gizmo rotate', f'loc {START} 0 3000 100', f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100').settle(30)
    t.hold(.4)
    swing(t, (0., 360., 1.4, lambda a: t.put('Lamp', rot=(0, a, 0))))
    t.do('gizmo move')
    swing(t, ((-90., -330., 130.), (-20., 0., 165.), 2.6, lambda p: t.put('Lamp', p)))
    t.hold(1.4)


def lampside(t, power, radius):
    night(room(t, eye=(-470., 30., 250.), target=(0., 0., 40.)) or t)
    lamp(t, (-70., -190., 120.), power, radius).do('show BillboardSprites 1', 'select Lamp', 'gizmo none', f'loc {START} 0 3000 100', f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100').settle(30)
    return t


def radius(t):         # 13: how far it reaches; the wire sphere is the radius
    lampside(t, 9000., 620.).hold(1.4)
    swing(t, (620., 210., 2.2, lambda v: t.give(LAMP + 'AttenuationRadius', v)))
    t.hold(2.6)


def power(t):          # 14: the same reach, brighter (0-215); then farther (216-)
    lampside(t, 3000., 420.).hold(.8)
    swing(t, (3000., 18000., 1.8, lambda v: t.give(LAMP + 'Intensity', v)))
    t.hold(1.)
    swing(t, (420., 900., 1.8, lambda v: t.give(LAMP + 'AttenuationRadius', v)))
    t.hold(1.)


def under(t, height=300., **kind):
    night(room(t, eye=(-430., -190., 250.), target=(0., 0., 140.)) or t)
    spot(t, (0., 0., height), (-90., 0., 0.), **kind).do('show BillboardSprites 1', 'select Spot', 'gizmo none', f'loc {START} 0 3000 100', f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100').settle(30)
    return t


def cone(t):           # 15: aim at one chair, the table, the other chair (0-263); then higher
    under(t, 300., inner=14., outer=22.).hold(.3)
    swing(t, (0., -21., .9, lambda a: t.put('Spot', rot=(-90. - a, 90., 0.))), (-21., 21., 2.4, lambda a: t.put('Spot', rot=(-90. - a, 90., 0.))), (21., 0., .8, lambda a: t.put('Spot', rot=(-90. - a, 90., 0.))))
    swing(t, (300., 620., 2.2, lambda z: t.put('Spot', (0., 0., z))))
    t.hold(1.)


def inner(t):          # 16: the inner cone grows towards the outer one, the edge gets sharp
    under(t, 300., inner=4., outer=34.).hold(2.4)
    swing(t, (4., 33., 2.6, lambda v: t.give(SPOT + 'InnerConeAngle', v)))
    t.hold(1.6)


def outer(t):          # 17: wide reaches the floor around, narrow only the table
    under(t, 300., inner=10., outer=16.).hold(.5)
    swing(t, (16., 46., 1.8, lambda v: t.give(SPOT + 'OuterConeAngle', v)), (0, 0, 1., lambda v: None), (46., 16., 1.8, lambda v: t.give(SPOT + 'OuterConeAngle', v)))
    t.hold(1.)


# --- camera and play --------------------------------------------------------------------------------

EYE0, EYE1, GAZE = (-170., -70., 150.), (-330., -150., 165.), (0., 5., 55.)


def shoot(t, inside):  # 18, 20, 21: one camera actor seen from outside and through its lens
    room(t, eye=(-640., 330., 430.), target=(-140., -30., 40.))
    p, y, _ = aim(EYE1, GAZE)
    t.do('actor Cam /Script/Engine.CameraActor {:.1f} {:.1f} {:.1f}'.format(*EYE0), f'loc {START} 0 3000 100', f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100')
    state = dict(at=EYE0, yaw=y + 34., fov=90.)

    def set_all():
        turn = (p, state['yaw'], 0.)
        t.put('Cam', state['at'], turn).give('Cam.CameraComponent.FieldOfView', state['fov'])
        if inside:
            t.cam(state['at'], turn=turn, fov=state['fov'])

    set_all()
    if inside:
        t.do('hide Cam 1')
    else:
        t.do('select Cam', 'gizmo move')
    t.settle(20).hold(1.)                                                        # 0-59
    back = lambda q, _: (state.update(at=mix(EYE0, EYE1, q)), set_all())
    turn = lambda q, _: (state.update(yaw=y + 34. * (1 - q)), set_all())
    lens = lambda a, b: lambda q, _: (state.update(fov=mix(a, b, q)), set_all())
    t.play(1.6, back)                                                            # 60-155
    if not inside:
        t.do('gizmo rotate')
    t.play(1.6, turn).hold(1.2)                                                  # 156-323
    if not inside:
        t.do('gizmo none')
    t.play(2.2, lens(90., 40.)).hold(1.6)                                        # 324-551


def working(t):        # 18: the view for working glides, the camera actor stays where it was put
    room(t)
    turn = aim(EYE1, GAZE)
    t.do('actor Cam /Script/Engine.CameraActor {:.1f} {:.1f} {:.1f}'.format(*EYE1), f'loc {START} 0 3000 100', f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100').put('Cam', EYE1, turn)
    ring = lambda a: (-140 + 470 * math.cos(math.radians(a)), -30 + 470 * math.sin(math.radians(a)), 330.)
    look = (-120., -30., 60.)
    t.cam(ring(100), look).settle(20)
    t.hold(.5)
    swing(t, (100., 205., 3.6, lambda a: t.cam(ring(a), look)), (205., 150., 2.2, lambda a: t.cam(ring(a), look)))
    t.do('select Cam')
    t.hold(1.4)


BEGIN = (-360., -250., 96.)


def start(t):          # 24, 25: the signpost (0-149), then the ball that is made there and moves
    room(t, eye=(-760., 120., 330.), target=(-150., -110., 55.))
    turn = (0., aim(BEGIN, (0., 0., 96.))[1], 0.)
    t.put(START, BEGIN, turn).do(ICONS, f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100', f'select {START}').settle(20)
    t.hold(2.5)
    t.do('select -', f'mesh Ball {BALL} 0 0 -500 0 0 0 0.4375 0.4375 0.4375').put('Ball', BEGIN).settle(8)
    t.hold(.7)                                                                  # 150-191
    way = [BEGIN, (-210., -215., 96.), (-190., 20., 96.), (-190., 190., 96.)]
    for a, b in zip(way, way[1:]):
        t.play(1.1, lambda q, _: t.put('Ball', mix(a, b, q)), lambda q: smooth(q) * .4 + q * .6)
    t.hold(.6)


def seen(t):           # 24: what the player sees from the signpost
    room(t, eye=BEGIN, target=(0., 0., 60.))
    t.hold(.5)


def bad(t):            # 26: overlapping the floor (0-119), lifted (120-215), turned to the table
    room(t, eye=(-600., -40., 230.), target=(-250., -170., 60.))
    face = aim(BEGIN, (0., 0., 96.))[1]
    low = (BEGIN[0], BEGIN[1], 40.)
    t.put(START, low, (0, face + 120, 0)).do(ICONS, f'set {START}.Sprite.bVisible False', f'set {START}.Sprite2.bVisible True', f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100',
                                           f'select {START}', 'gizmo none').settle(20)          # the gizmo would hide the word BADsize
    t.hold(1.9)
    t.do('gizmo move').hold(.1)
    t.do('axis z').play(1.2, lambda q, _: t.put(START, mix(low, BEGIN, q)))
    t.do('axis none', f'set {START}.Sprite.bVisible True', f'set {START}.Sprite2.bVisible False', f'select {START}').settle(4)
    t.hold(.4)
    t.do('gizmo rotate')
    swing(t, (120., 0., 1.6, lambda a: t.put(START, rot=(0, face + a, 0))))
    t.hold(1.2)


def fixed(t):          # 29: the placed camera's view while the ball crosses it
    room(t, eye=EYE1, target=GAZE)
    t.do(f'mesh Ball {BALL} 0 0 -500 0 0 0 0.4375 0.4375 0.4375').put('Ball', (-190., -230., 96.)).settle(20)
    t.hold(1.)
    way = [(-190., -230., 96.), (-170., 10., 96.), (-60., 230., 96.), (150., 160., 96.), (150., -120., 96.)]
    for a, b in zip(way, way[1:]):
        t.play(1.3, lambda q, _: t.put('Ball', mix(a, b, q)), lambda q: smooth(q) * .3 + q * .7)
    t.hold(.6)


# --- sky ---------------------------------------------------------------------------------------------

CLOUD = 'actor Cloud /Script/Engine.VolumetricCloud 0 0 0'


def outdoors(t, pitch, yaw, eye, target, clouds=True):
    t.do(ROOM, 'show BillboardSprites 0', 'show Grid 0', 'select -', 'gizmo none', 'view lit')
    if clouds:
        t.do(CLOUD)
    sun(t, pitch, yaw)
    t.cam(eye, target).settle(90)
    return t


def up(t):             # 31: from the table to the sky
    room(t, eye=(-430., -150., 120.), target=(0., 0., 60.))
    t.do(CLOUD).settle(90)
    t.hold(.5)
    t.play(2.6, lambda q, _: t.cam((-430., -150., 120.), (0., 0., mix(60., 330., q))))
    t.hold(2.4)


def dusk(t):           # 32, 33: looking towards the sun while it goes down
    room(t, eye=(-470., 0., 120.), target=(0., 0., 105.))
    t.do(CLOUD, f'set {SKYLIGHT}bRealTimeCapture True')
    sun(t, -46, 170).settle(90)
    t.hold(1.)
    swing(t, (-46., -1.5, 5.2, lambda p: sun(t, p, 170)))
    t.hold(1.6)


def rayleigh(t):       # 34: blue air, pink air, then dust around the sun
    outdoors(t, -24., 182., (-470., 0., 120.), (0., 0., 250.), False)
    a, b = (.175287, .409607, 1.), (1., .30, .62)
    paint = lambda c: t.do('set {}RayleighScattering (R={:.4f},G={:.4f},B={:.4f},A=1.0)'.format(SKYAIR, *c))
    t.hold(.8)
    swing(t, (a, b, 2.4, paint))
    t.hold(1.6)
    swing(t, (b, a, .8, paint), (.003996, .05, 2.2, lambda v: t.give(SKYAIR + 'MieScatteringScale', v)))
    t.hold(1.4)


def cloud(t):          # 35: thick clouds, their bright side follows the sun
    outdoors(t, -28., 60., (0., 0., 200.), (900., 0., 560.))
    t.hold(1.2)
    swing(t, (60., 300., 6., lambda y: sun(t, -28, y)))
    t.hold(.8)


PHOTO = '/Game/StarterContent/HDRI/HDRI_Epic_Courtyard_Daylight.HDRI_Epic_Courtyard_Daylight'


def photo_dome(t, gain=1.):
    """A photograph of the sky on the inside of a large ball. It has its own light, so nothing in the level can change it."""
    t.do('material Photo Opaque', 'node Photo Eye CameraVectorWS', 'node Photo Turn Multiply', 'value Photo Turn ConstB -1', 'node Photo Look TextureSample', f'value Photo Look Texture {PHOTO}',
         'value Photo Look SamplerType SAMPLERTYPE_Color', 'node Photo Gain Multiply', f'value Photo Gain ConstB {gain}', 'node Photo None Constant',
         'link Photo Eye - Turn A', 'link Photo Turn - Look UVs', 'link Photo Look RGB Gain A', 'link Photo Gain - EmissiveColor', 'link Photo None - Specular', 'compile Photo')
    return t.do('mesh Dome /Engine/EngineSky/SM_SkySphere.SM_SkySphere 0 0 0 0 0 0 40 40 40', 'mat Dome 0 @Photo')


def picture(t):        # 36: a photograph as the sky; the light turns and the clouds stay
    t.do(ROOM, 'show BillboardSprites 0', 'show Grid 0', 'select -', 'gizmo none', 'view lit', f'hide {AIR} 1', 'hide VolumetricCloud 1', 'show Fog 0')
    photo_dome(t)
    t.do(f'set {SKYLIGHT}bRealTimeCapture False', f'set {SKYLIGHT}SourceType SLS_SpecifiedCubemap', f'set {SKYLIGHT}Cubemap {PHOTO}')
    room_part(t)
    sun(t, -40, 62)
    t.cam((150., -430., 62.), (0., 0., 238.), fov=102.).settle(90)          # clouds above a building, the table in front
    t.hold(1.2)
    swing(t, (62., 200., 3.4, lambda y: sun(t, -40, y)))
    t.hold(1.)


def room_part(t):
    from takes_1_2 import A, B, T, TABLE
    t.do(f'mesh Table {TABLE} 0 0 0', f'mesh Chair_A {CHAIR} {A[0]} {A[1]} 0 0 90 0', f'mesh Chair_B {CHAIR} {B[0]} {B[1]} 0 0 -90 0')


def capture(t):        # 37: red sky, blue shade (0-149); real time capture on (150-)
    room(t, eye=(-360., 20., 150.), target=(0., 0., 62.))
    t.do(f'set {SKYLIGHT}bRealTimeCapture False').settle(30)
    sun(t, -2.5, 172).settle(20)
    t.hold(2.5)
    t.do(f'set {SKYLIGHT}bRealTimeCapture True').settle(60)
    t.hold(3.)


# --- fog -----------------------------------------------------------------------------------------------

def rows_of(t, eye=(-520., -60., 190.), target=(1200., 40., 120.)):
    """Pairs of pillars that go away from the camera, a chair in front, a mountain of rocks behind."""
    t.do(ROOM, 'rot DirectionalLight -36 40 0', 'show BillboardSprites 0', 'show Grid 0', 'select -', 'gizmo none', 'view lit')
    t.do(f'mesh Chair {CHAIR} -260 -150 0 0 160 0')
    for i, x in enumerate((150, 900, 1900, 3400, 5600, 8800)):
        for side in (-1, 1):
            t.do(f'mesh Pillar{i}{"ab"[side > 0]} /Game/StarterContent/Architecture/Pillar_50x500.Pillar_50x500 {x} {side * 330 + (0 if side > 0 else -50)} 0')
    for i, (x, y, z, s) in enumerate(((21000, -4200, -900, 52), (23000, 2300, -1200, 66), (26000, -9500, -1000, 60), (25500, 9000, -900, 50))):
        t.do(f'mesh Hill{i} {PROPS}SM_Rock.SM_Rock {x} {y} {z} 0 {i * 71} 0 {s} {s} {s * .8}')
    t.give(HAZE + 'FogDensity', 0.).give(HAZE + 'FogHeightFalloff', .05).give(HAZE + 'StartDistance', 0.)
    t.put(FOG, (0., 0., 0.))
    t.cam(eye, target).settle(60)
    return t


def fog(t):            # 38: far things fade
    rows_of(t).hold(1.)
    swing(t, (0., .06, 3., lambda v: t.give(HAZE + 'FogDensity', v)))
    t.hold(2.)


def hill(t):           # 39: the foot of the mountain is hazy, the top is clear
    rows_of(t, (-520., 0., 420.), (9000., 0., 1500.))
    t.give(HAZE + 'FogHeightFalloff', 1.6).hold(.6)          # .12 would leave the top as hazy as the foot
    swing(t, (0., .5, 2.6, lambda v: t.give(HAZE + 'FogDensity', v)))
    t.hold(3.)


def falloff(t):        # 40: thicker (0-203), then only near the ground
    rows_of(t).hold(.4)
    swing(t, (0., .12, 1.8, lambda v: t.give(HAZE + 'FogDensity', v)))
    t.hold(1.2)
    swing(t, (.05, 2.4, 2.6, lambda v: t.give(HAZE + 'FogHeightFalloff', v)), ease=lambda q: q * q)
    t.hold(1.6)


def clear(t):          # 41: the chair in front is hazy, then the fog begins 10 m away
    rows_of(t)
    t.give(HAZE + 'FogDensity', .5).settle(10).hold(1.6)
    swing(t, (0., 1000., 2.6, lambda v: t.give(HAZE + 'StartDistance', v)))
    t.hold(1.6)


def beam(t):           # 42: the same spot light without (0-89) and with volumetric fog, then turning. scattering raised so that the beam reads on a phone
    night(room(t, eye=(-430., -120., 190.), target=(0., 0., 140.)) or t)
    t.do('show Fog 1').give(HAZE + 'FogDensity', .1).give(HAZE + 'FogHeightFalloff', .02)
    spot(t, (0., -230., 420.), (-62., 90., 0.), 60000., 9., 15.).do('select -', f'set {SPOT}VolumetricScatteringIntensity 20').settle(30)
    t.hold(1.5)
    t.do(f'set {HAZE}bEnableVolumetricFog True').settle(40)
    t.hold(1.2)
    swing(t, (-62., -84., 1.6, lambda p: t.put('Spot', rot=(p, 90, 0))), (-84., -56., 2., lambda p: t.put('Spot', rot=(p, 90, 0))))
    t.hold(.8)


# --- practice -------------------------------------------------------------------------------------------

LEFT, RIGHT = (-260., -330., 100.), (-260., 330., 150.)


def plan(t):           # 44: from above: the signpost on the left, the camera on the right
    room(t)
    t.put(START, LEFT, (0., aim(LEFT, (0., 0., 60.))[1], 0.)).do('actor Cam /Script/Engine.CameraActor {:.1f} {:.1f} {:.1f}'.format(*RIGHT)).put('Cam', RIGHT, aim(RIGHT, (0., 0., 60.)))
    t.do(ICONS, f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100').cam((-820., 0., 720.), (-60., 0., 0.)).settle(30)
    t.hold(1.)


def sides(t):          # 44: what play shows from the left (0-29) and from the right (30-59)
    room(t)
    t.cam(LEFT, (0., 0., 60.)).settle(20).hold(.5)
    t.cam(RIGHT, (0., 0., 60.)).settle(20).hold(.5)


# --- the longer lesson (2026-12-26) ---------------------------------------------------------------

SLOT = 'LightColor (R={:.0f},G={:.0f},B={:.0f},A=255)'
AWAY = (f'loc {START} 0 3000 100', f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100')


def tint(t, slot, a, b, seconds, more=None):
    """A light goes from one color to another; the color is kept with the numbers of the frame."""
    def step(q, _):
        c = mix(a, b, q)
        t.do(f'set {slot}' + SLOT.format(*c))
        t.values.setdefault('Color', {})['rgb'] = tuple(round(v) for v in c)
        if more:
            more(q)
    t.play(seconds, step)


WHITE, ORANGE, BLUE = (255., 255., 255.), (255., 128., 40.), (70., 110., 255.)


def suncolor(t):       # 10: white (0-59), orange (60-, held 144-215), blue (216-, held 300-383), white again
    sunset_ready(t, -32.)
    t.values['Color'] = dict(rgb=(255, 255, 255))
    t.settle(30).hold(1.)
    tint(t, SUNLIGHT, WHITE, ORANGE, 1.4)
    t.hold(1.2)
    tint(t, SUNLIGHT, ORANGE, BLUE, 1.4)
    t.hold(1.4)
    tint(t, SUNLIGHT, BLUE, WHITE, 1.)
    t.hold(.8)


def lampcolor(t):      # 16: warm (0-119), white (120-209), purple (210-)
    night(room(t, eye=(-430., -150., 215.), target=(0., 0., 50.)) or t)
    lamp(t, (-20., 0., 165.), 9000., 620., (255, 170, 80)).do(ICONS, 'select -', 'gizmo none', *AWAY).settle(30)
    for color, seconds in (((255., 170., 80.), 2.), ((235., 243., 255.), 1.5), ((165., 60., 255.), 2.4)):
        t.do(f'set {LAMP}' + SLOT.format(*color)).settle(12)
        t.hold(seconds)


def lamps(t):          # 17: a red lamp (0-89), a blue one as well (90-179), brighter with two white ones more (180-)
    night(room(t, eye=(-470., 0., 330.), target=(0., 0., 20.)) or t)
    lamp(t, (-60., -150., 120.), 9000., 420., (255, 20, 20)).do(ICONS, 'select -', 'gizmo none', *AWAY).settle(30)
    t.hold(1.5)
    for name, at, color in (('Lamp2', (-60., 150., 120.), (30, 40, 255)), ('Lamp3', (110., -110., 130.), (255, 230, 190)), ('Lamp4', (110., 110., 130.), (255, 230, 190))):
        slot = f'{name}.PointLightComponent.'
        t.do('actor {} /Script/Engine.PointLight {:.1f} {:.1f} {:.1f}'.format(name, *at), f'set {slot}IntensityUnits Unitless', f'set {slot}Intensity 9000', f'set {slot}AttenuationRadius 420',
             f'set {slot}' + SLOT.format(*color), 'select -').settle(16)
        t.hold(1.5)
    t.hold(1.)


def stage(t):          # 21: three actors in daylight (0-59), the lights out (60-107), one lit (108-215); then one crate of six (216-)
    from takes_5_3 import TURN, act, person, place
    t.do(ROOM, 'show BillboardSprites 0', 'show Grid 0', 'select -', 'gizmo none', 'view lit', 'cmd r.TSR.ShadingRejection.Flickering 0')
    names = ('Body', 'Body1', 'Body2')
    for i, name in enumerate(names):
        person(t, name, 0., -190. + 190. * i)
        place(t, 0., turn=TURN + 180, name=name, y=-190. + 190. * i)

    def breathe(seconds, start):
        t.play(seconds, lambda q, now: [act(t, 'idle', start + now + .9 * i, name) for i, name in enumerate(names)], linear)
    for i, name in enumerate(names):
        act(t, 'idle', .9 * i, name)
    sun(t, -38, 20)
    t.cam((-560., 0., 170.), (0., 0., 105.), fov=66.).settle(60)
    breathe(1., 0.)
    night(t, .1, .05)
    t.settle(20)
    breathe(.8, 1.)
    spot(t, (-90., 0., 470.), (-78., 0., 0.), 60000., 9., 15.).do('select -', 'show BillboardSprites 0').settle(20)
    breathe(1.8, 1.8)
    for name in names:
        place(t, 0., name=name, y=9000.)
    for i in range(6):
        t.do(f'mesh Crate{i} {CUBE} {(-60, 90)[i % 2]} {-300 + 120 * i} 35 0 {i * 23} 0 .7 .7 .7', f'mat Crate{i} 0 /Game/StarterContent/Materials/M_Wood_Oak.M_Wood_Oak')
    t.do('mesh Prize /Engine/BasicShapes/Sphere.Sphere 90 60 100 0 0 0 .6 .6 .6', 'mat Prize 0 /Game/StarterContent/Materials/M_Metal_Gold.M_Metal_Gold')
    t.give(SKYLIGHT + 'Intensity', .5).give(SUNLIGHT + 'Intensity', .2)
    t.put('Spot', (-60., 60., 500.), (-72., 0., 0.)).give(SPOT + 'OuterConeAngle', 14.).settle(24)
    t.hold(2.2)


def fourlights(t):     # 22: only the sun (0-59), only the sky (60-119), only a bulb (120-179), only a spot light (180-239)
    room(t, eye=(-430., -170., 215.), target=(0., 0., 45.))
    sun(t, -38, 40)
    t.give(SKYLIGHT + 'Intensity', .25).settle(30).hold(1.)
    t.give(SKYLIGHT + 'Intensity', 1.).do(f'set {SUNLIGHT}LightingChannels (bChannel0=False,bChannel1=True,bChannel2=False)').settle(40)      # the sun still colours the sky
    t.hold(1.)
    night(t, .1, .02)
    lamp(t, (-20., 0., 165.), 9000., 520.).do('select -', 'show BillboardSprites 0').settle(24)
    t.hold(1.)
    t.give(LAMP + 'Intensity', 0.)
    spot(t, (0., 0., 420.), (-90., 0., 0.), 60000., 13., 22.).do('select -').settle(24)
    t.hold(1.)


def pushed(t, inside=False):   # 30: the signpost at its place (0-59), pushed back 4 m (60-131), held (-179), turned (180-239), held
    room(t, eye=(-1150., 420., 470.), target=(-330., -170., 60.))
    face = aim(BEGIN, (0., 0., 96.))[1]
    far = tuple(BEGIN[k] - 400 * v for k, v in enumerate((math.cos(math.radians(face)), math.sin(math.radians(face)), 0.)))

    def at(place, turn):
        t.put(START, place, (0., turn, 0.))
        if inside:
            t.cam(place, turn=(-3., turn, 0.))
    if not inside:
        t.do(ICONS, f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100', f'select {START}', 'gizmo move')
    at(BEGIN, face)
    t.settle(24).hold(1.)
    t.play(1.2, lambda q, _: at(mix(BEGIN, far, q), face)).hold(.8)
    if not inside:
        t.do('gizmo rotate')
    t.play(1., lambda q, _: at(far, face + 38 * q)).hold(1.4)


def pushed_in(t):
    pushed(t, True)


FOUR = [(-300., -300., 96.), (-300., 300., 96.), (300., 300., 96.), (300., -300., 96.)]


def many(t):           # 33: four balls in one place (0-89), four signposts (90-149), everybody at an own one (150-)
    room(t, eye=(-900., 0., 640.), target=(-20., 0., 20.))
    t.do(f'loc {SUN} 0 3000 100', f'loc {SKY} 0 3000 100', ICONS)
    place_ = (-300., -300., 96.)
    turn = lambda p: aim(p, (0., 0., 96.))[1]
    t.put(START, place_, (0., turn(place_), 0.))
    colors = ('M_Metal_Gold', 'M_Metal_Copper', 'M_Metal_Steel', 'M_Wood_Oak')
    for i, mat in enumerate(colors):
        t.do(f'mesh Ball{i} {BALL} 0 0 -500 0 0 0 0.4375 0.4375 0.4375', f'mat Ball{i} 0 /Game/StarterContent/Materials/{mat}.{mat}').put(f'Ball{i}', tuple(v + 14 * w for v, w in zip(place_, ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0))[i])))
    t.settle(40).hold(1.5)
    for i, p in enumerate(FOUR[1:], 1):
        t.do('actor Start{} /Script/Engine.PlayerStart {:.1f} {:.1f} {:.1f}'.format(i, *p)).put(f'Start{i}', p, (0., turn(p), 0.))
        t.do('select -').hold(1 / 3)
    t.play(1.2, lambda q, _: [t.put(f'Ball{i}', mix(place_, p, q)) for i, p in enumerate(FOUR)])
    t.hold(1.8)


def fogcolor(t):       # 50: plain fog (0-59), a green swamp (60-, held -215), an orange desert (216-, held)
    rows_of(t)
    t.give(HAZE + 'FogDensity', .07).give(HAZE + 'FogHeightFalloff', .12).settle(20).hold(1.)
    paint = lambda c: t.do('set {}FogInscatteringLuminance (R={:.4f},G={:.4f},B={:.4f},A=1.0)'.format(HAZE, *c))
    clear_, green, orange = (0., 0., 0.), (.05, .55, .08), (1.1, .42, .06)
    swing(t, (clear_, green, 1.2, paint))
    t.hold(1.4)
    swing(t, (green, orange, 1.2, paint))
    t.hold(1.8)


def evening(t):        # 51, 55: day (0-59), the sun goes down (60-203), a bulb (204-275), a little fog (276-419); night (420-)
    room(t, eye=(-470., -120., 190.), target=(0., 20., 75.))
    t.do(f'set {SKYLIGHT}bRealTimeCapture True', f'loc {START} 0 3000 100')
    t.give(HAZE + 'FogDensity', .0).give(HAZE + 'FogHeightFalloff', .2)
    sun(t, -46, 160).settle(60).hold(1.)
    swing(t, (-46., -3., 2.4, lambda p: sun(t, p, 160)))
    lamp(t, (-10., 0., 170.), 0., 520., (255, 176, 92)).do('select -')
    swing(t, (0., 2600., .6, lambda v: t.give(LAMP + 'Intensity', v)))
    t.hold(.6)
    swing(t, (0., .09, 1.2, lambda v: t.give(HAZE + 'FogDensity', v)))
    t.hold(1.2)
    t.give(HAZE + 'FogDensity', 0.)
    night(sun(t, -40, 160), .22, .2)
    t.do(f'set {SUNLIGHT}' + SLOT.format(120, 150, 255)).give(LAMP + 'Intensity', 7000.).settle(40)
    t.hold(1.5)


NEW = {'2.2-suncolor': suncolor, '2.2-lampcolor': lampcolor, '2.2-lamps': lamps, '2.2-stage': stage, '2.2-fourlights': fourlights, '2.2-pushed': pushed, '2.2-pushed-in': pushed_in,
       '2.2-many': many, '2.2-fogcolor': fogcolor, '2.2-evening': evening}
TAKES = {'2.2-' + name: take for name, take in dict(
    wrong=wrong, cube=cube, sunmove=sunmove, sunturn=sunturn, sunlow=sunlow, sunpower=sunpower, shade=shade, point=point, radius=radius, power=power, cone=cone, inner=inner,
    outer=outer, outside=lambda t: shoot(t, False), inside=lambda t: shoot(t, True), working=working, start=start, seen=seen, bad=bad, fixed=fixed, up=up, dusk=dusk,
    rayleigh=rayleigh, cloud=cloud, picture=picture, capture=capture, fog=fog, hill=hill, falloff=falloff, clear=clear, beam=beam, plan=plan, sides=sides).items()}
FILL = {f'2.2-{n}': {} for n in 'wrong cube sunpower power radius point sunmove sunturn outside working start bad fixed plan'.split()} | {'2.2-sunlow': dict(wide=.6, tall=.5)}

TAKES |= NEW
