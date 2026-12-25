"""Lesson 4.1: the engine's Fountain emitter in a square at night. One value differs from take to take; the camera and the random seed stay.

`fx watch` writes every particle of every frame into the clip's .json, so that the lesson can follow one drop and count them.
"""
import math

from film import mix, smooth
from surfaces import function, graph, shape, solid
from takes_1_2 import CUBE, linear, path
from takes_2_1 import BALL, CONE, TUBE, bare
from takes_2_2 import night

FOUNTAIN = '/Niagara/DefaultAssets/Templates/Emitters/Fountain.Fountain'
SPOUT = (0., 0., 64.)
EYE, LOOK, WIDE = (-800., -50., 240.), (0., 0., 208.), 60.
SPAWN, FLY = 'ParticleSpawnScript ', 'ParticleUpdateScript '
STATE = 'EmitterUpdateScript EmitterState '
VALUES = dict(rate='EmitterUpdateScript SpawnRate SpawnRate', loop=STATE + 'Loop_Behavior', seconds=STATE + 'Loop_Duration', response=STATE + 'Inactive_Response',
              living=SPAWN + 'InitializeParticle Lifetime_Mode', life=SPAWN + 'InitializeParticle Lifetime', life_min=SPAWN + 'InitializeParticle Lifetime_Min',
              life_max=SPAWN + 'InitializeParticle Lifetime_Max', size_min=SPAWN + 'InitializeParticle Uniform_Sprite_Size_Min', size_max=SPAWN + 'InitializeParticle Uniform_Sprite_Size_Max',
              color=SPAWN + 'InitializeParticle Color', velocity=SPAWN + 'AddVelocity Velocity_Mode', slow=SPAWN + 'AddVelocity Velocity_Speed/Minimum', fast=SPAWN + 'AddVelocity Velocity_Speed/Maximum',
              angle=SPAWN + 'AddVelocity Cone_Angle', axis=SPAWN + 'AddVelocity Cone_Axis', born=SPAWN + 'ShapeLocation Shape_Primitive', radius=SPAWN + 'ShapeLocation Sphere_Radius',
              long=SPAWN + 'ShapeLocation Cone_Length', open=SPAWN + 'ShapeLocation Cone_Angle', inner=SPAWN + 'ShapeLocation Cone_Inner_Angle',
              pull=FLY + 'GravityForce Gravity', drag=FLY + 'Drag Drag')
FINISH, KILL = 'Complete (Let Particles Finish then Kill Emitter)', 'Kill (Emitter and Particles Die Immediately)'


def emitter(t, system, name='Fountain', material=None, gravity=True, seed=7, **values):
    t.fx('emitter', system, name, FOUNTAIN).fx('seed', system, name, seed)
    for key, value in values.items():
        t.fx('value', system, name, *VALUES[key].split(), value.replace(' ', '_') if isinstance(value, str) else value)
    if not gravity:
        t.fx('module', system, name, 'ParticleUpdateScript', 'GravityForce', 0)
    if material:
        t.fx('sprite', system, name, material)
    return t


def system(t, name='Water', **values):
    emitter(t.fx('new', name), name, **values)
    return t.fx('compile', name)


def run(t, before=2.5, name='Water', actor='Jet', at=SPOUT):
    """Place the system and let it run unseen for a while; before=0 starts with the first drop."""
    t.fx('place', actor, name, *map(float, at)).settle(8)
    t.fx('restart', actor)
    return t.settle(round(before * 60)) if before else t


def square(t, eye=EYE, look=LOOK, fov=WIDE):
    """Wet stone, a low basin and a spout in the dark; two lamps show how far away things are."""
    solid(t)
    bare(t, eye, look, fov=fov)
    night(t, 1.2, .5)
    shape(t, 'Rim', TUBE, (0, 0, 14), scale=(4.4, 4.4, .28), Color=(.21, .22, .24), Metallic=0., Roughness=.75)
    shape(t, 'Pool', TUBE, (0, 0, 14.6), scale=(4.06, 4.06, .28), Color=(.012, .03, .05), Metallic=0., Roughness=.12)
    shape(t, 'Spout', TUBE, (0, 0, 40), scale=(.26, .26, .46), Color=(.21, .22, .24), Metallic=0., Roughness=.6)
    for i, y in enumerate((-430., 430.)):
        shape(t, f'Post{i}', TUBE, (260, y, 130), scale=(.07, .07, 2.6), Color=(.03, .03, .035), Metallic=0., Roughness=.5)
        shape(t, f'Globe{i}', BALL, (260, y, 268), scale=(.26, .26, .26), Color=(1., .72, .38), Metallic=0., Roughness=1., Glow=9.)
        t.do(f'set Globe{i}.StaticMeshComponent.CastShadow False', f'actor Light{i} /Script/Engine.PointLight 260 {y} 268')
        for prop, value in (('IntensityUnits', 'Candelas'), ('Intensity', 30), ('AttenuationRadius', 900), ('LightColor', '(R=255,G=206,B=146,A=255)'), ('SourceRadius', 13)):
            t.do(f'set Light{i}.PointLightComponent.{prop} {value}')
    return t.settle(70)


# --- materials of the drops --------------------------------------------------------------------------

def mine(t, name='Mine', fades=False, still=False):
    """The lesson's own material: yellow light, a round slope for the opacity. fades: times the particle's own alpha."""
    nodes = [('Yellow', 'Constant4Vector'), ('Middle', 'Constant2Vector'), ('Half', 'Constant'), ('Round', 'MaterialFunctionCall', function('RadialGradientExponential'))]
    links = [('Yellow', '-', 'EmissiveColor'), ('Middle', '-', 'Round', 'CenterPosition'), ('Half', '-', 'Round', 'Radius')]
    if fades:
        nodes += [('Drop', 'ParticleColor'), ('Times', 'Multiply')]
        links += [('Round', '-', 'Times', 'A'), ('Drop', 'A', 'Times', 'B'), ('Times', '-', 'Opacity')]
    else:
        links += [('Round', '-', 'Opacity')]
    return graph(t, name, 'Translucent Sprites', nodes, links, [('Yellow', 'Constant', '(R=1,G=1,B=0,A=1)'), ('Middle', 'R', '0.5'), ('Middle', 'G', '0.5'), ('Half', 'R', '0.5')])


def plate(t):
    """The bare square that a sprite is: one color to its corners."""
    return graph(t, 'Plate', 'Translucent Sprites', [('Color', 'Constant3Vector'), ('Full', 'Constant')], [('Color', '-', 'EmissiveColor'), ('Full', '-', 'Opacity')],
                 [('Color', 'Constant', '(R=0.72,G=0.86,B=1,A=1)'), ('Full', 'R', '0.92')])


# --- takes ----------------------------------------------------------------------------------------------

def sway(t, seconds, a=EYE, b=(-790., 60., 240.), look=LOOK):
    return path(t, a, b, seconds, look, ease=linear)


def hook(t):           # 1, 3, 4, 50: the fountain as it comes; the lesson follows single drops
    square(t)
    system(t)
    run(t).fx('watch', 'Jet')
    sway(t, 12.)


def plain(t, seconds=8., watch=True, **values):
    """The fixed camera of all comparisons."""
    square(t)
    system(t, **values)
    run(t)
    if watch:
        t.fx('watch', 'Jet')
    return t.hold(seconds)


def rate(t):           # 17, 18: SpawnRate 100 (0-239), 10 (240-479)
    square(t)
    system(t, 'Many', rate=100.)
    system(t, 'Few', rate=10.)
    run(t, name='Many', actor='Many')
    t.hold(4.)
    t.do('remove Many')
    run(t, name='Few', actor='Few')
    t.hold(4.)


SLOWLY = dict(rate=10., living='Direct Set', life=2., gravity=False, velocity='In Cone', angle=26., slow=135., fast=135., drag=0., size_min=16., size_max=16., radius=5.)


def count(t):          # 21-23: ten a second, two seconds each, from nothing. without gravity, so that they can be counted
    square(t)
    system(t, **SLOWLY)
    run(t, 0.).fx('watch', 'Jet')
    t.hold(5.5)


def once(response):    # 24-26: two seconds of water, then the tap is closed
    def take(t):
        square(t)
        system(t, loop='Once', seconds=2., response=response)
        run(t, 0.).fx('watch', 'Jet')
        t.hold(5.)
    return take


def aimed(angle):      # 27: the same fountain with a narrow and with a wide cone
    return lambda t: plain(t, 5., False, angle=angle)


def float_(t):         # 29: from the first drop on, without gravity; the camera has to go back
    square(t)
    system(t, gravity=False)
    run(t, 0.).fx('watch', 'Jet')
    t.hold(.4)
    path(t, EYE, (-2050., -120., 420.), 2.6, LOOK, (0., 0., 640.))
    t.hold(3.)


def drag(t):           # 30: Drag 2 instead of 0.25
    plain(t, 5., False, drag=2.)


SHEETS = dict(rate=16., size_min=26., size_max=26., slow=560., fast=640., angle=26.)


def facing(material):  # 33, 34: the camera goes round; every plate keeps looking at it
    def take(t):
        square(t)
        plate(t)
        system(t, material=material, **SHEETS)
        run(t)

        def step(q, _):
            a = math.radians(mix(200., 80., q))
            t.cam((430. * math.cos(a), 430. * math.sin(a), 230.), (0., 0., 190.), fov=WIDE)
        t.play(7., step, linear)
    return take


def yellow(fades):     # 39, 40: the own material; with fades=True it also reads the particle's alpha. same drops as in plain
    def take(t):
        square(t)
        mine(t, 'MineFade' if fades else 'Mine', fades)
        system(t, material='@MineFade' if fades else '@Mine')
        run(t)
        t.hold(7.)
    return take


def big(t, **values):
    square(t)
    mine(t)
    return system(t, material='@Mine', size_min=10., size_max=100., **values)


def sizes(t):          # 41: 10 to 100
    run(big(t))
    t.hold(6.)


ALL_WAYS = dict(gravity=False, velocity='From Point', slow=100., fast=1000.)


def point(t):          # 42: no gravity, away from one point; the fast ones get ahead
    run(big(t, **ALL_WAYS), 0.)
    t.hold(.5)
    path(t, EYE, (-1500., -100., 330.), 2.5, LOOK, (0., 0., 120.))
    t.hold(4.)


OPEN = dict(ALL_WAYS, born='Cone', long=1., open=90., inner=0.)


def cone(t):           # 43: born inside a cone, so they leave inside a cone
    big(t, **OPEN)
    path_eye = (-1500., -100., 330.)
    t.cam(path_eye, (0., 0., 330.), fov=WIDE)
    run(t, 0.)
    t.hold(6.)


def placed(t):         # 46: the square without a fountain (0-89), then the system lies in it
    big(t, **OPEN)
    t.cam((-1250., -420., 420.), (0., 0., 250.), fov=WIDE)
    t.settle(20)
    t.hold(1.5)
    run(t, 0.)
    path(t, (-1250., -420., 420.), (-1250., 120., 420.), 6., (0., 0., 250.), ease=smooth)


def rocket(t, smoke=(.1, .11, .125, .3), gap=110., still=False):         # 5, 6: fire that is gone at once, smoke that stays: two emitters in one system
    solid(t)
    here = lambda y: (0., y, 230.)
    view = lambda y: ((-760., y - 95., 250.), (0., y - 95., 232.))
    bare(t, *view(0.), fov=WIDE)
    night(t, 1.1, .5)
    metal = dict(Metallic=.2, Roughness=.35)
    shape(t, 'Body', TUBE, here(0.), (0, 0, 90), (.5, .5, 1.5), Color=(.75, .77, .8), **metal)
    shape(t, 'Nose', CONE, here(103.), (0, 0, 90), (.5, .5, .56), Color=(.85, .12, .08), **metal)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        shape(t, f'Fin{i}', CUBE, (36 * math.cos(a), -58., 230 + 36 * math.sin(a)), (45 + 90 * i, 0, 0), (.34, .4, .05), Color=(.85, .12, .08), **metal)
    shape(t, 'Nozzle', TUBE, here(-82.), (0, 0, 90), (.3, .3, .16), Color=(.05, .05, .06), **metal)
    for name in ('Nose', 'Nozzle', *(f'Fin{i}' for i in range(4))):
        t.do(f'attach {name} Body')
    t.fx('new', 'Trail')
    back = dict(velocity='In Cone', gravity=False)
    emitter(t, 'Trail', 'Smoke', rate=46., life_min=1.9, life_max=2.7, size_min=44., size_max=78., color=smoke, slow=60., fast=130., angle=34., axis=(0., -1., 0.), radius=9., **back)
    for key, value in (('UsePositionOffset', ('true',)), ('Position_Offset', (0., -gap, 0.))):          # behind the fire, so that the fire is seen
        t.fx('value', 'Trail', 'Smoke', 'ParticleSpawnScript', 'InitializeParticle', key, *value)
    emitter(t, 'Trail', 'Fire', seed=3, rate=170., life_min=.14, life_max=.34, size_min=20., size_max=38., color=(1., .22, .015, .8), slow=300., fast=520., angle=13., axis=(0., -1., 0.), radius=6., **back)
    t.fx('compile', 'Trail')
    t.settle(60)
    t.fx('place', 'Engine', 'Trail', *here(-92.)).settle(8)
    t.do('attach Engine Body').fx('restart', 'Engine')

    def step(_, s):
        y = 190. * s
        t.put('Body', here(y))
        t.cam(*view(y), fov=WIDE)
    for i in range(170):                                   # the smoke is already there when the take begins
        step(0, i / 60)
        t.settle(1)
    if still:
        return
    t.play(8., lambda _, s: step(0, s + 170 / 60), linear)


TAKES = {'4.1-hook': hook, '4.1-plain': plain, '4.1-rate': rate, '4.1-count': count, '4.1-finish': once(FINISH), '4.1-kill': once(KILL), '4.1-narrow': aimed(6.), '4.1-wide': aimed(80.),
         '4.1-float': float_, '4.1-drag': drag, '4.1-plates': facing('@Plate'), '4.1-rounds': facing(None), '4.1-yellow': yellow(False), '4.1-fades': yellow(True), '4.1-sizes': sizes,
         '4.1-point': point, '4.1-cone': cone, '4.1-placed': placed, '4.1-short': lambda t: plain(t, 6., living='Direct Set', life=.8), '4.1-half': lambda t: plain(t, 6., rate=45.), '4.1-rocket': rocket}
