"""Lesson 4.2: two fountains that take turns, a curve read with the age of a drop, a module that makes drops grow. The square of 4.1.

Seconds in a take are the seconds of the system: a take that starts with the first drop has its frame 0 at time 0.
"""
from film import mix
from surfaces import shape
from takes_1_2 import linear, path
from takes_2_1 import TUBE
from takes_4_1 import EYE, FLY, LOOK, SPAWN, STATE, VALUES, WIDE, emitter, mine, run, square

HANGING = '/Niagara/DefaultAssets/Templates/Emitters/HangingParticulates.HangingParticulates'
SIDE = 110.
LIFE = 1.75                                                    # the longest life of a drop in the engine's Fountain
VALUES.update(delayed=STATE + 'UseLoopDelay', delay=STATE + 'Loop_Delay', moved=SPAWN + 'InitializeParticle UsePositionOffset', move=SPAWN + 'InitializeParticle Position_Offset')
ALPHA = FLY + 'ScaleColor Scale_Alpha/FloatCurve'
UP_DOWN, EARLY, FLAT = (0, 0, .5, 1, 1, 0), (0, 0, .2, 1, 1, 0), (0, 0, 1, 0)
STREAM = dict(size_min=12., size_max=44.)                      # the yellow lights


def curve(t, system, name, points, kind='linear'):
    return t.fx('curve', system, name, *ALPHA.split(), kind, *map(float, points))


def pond(t, spouts=(-SIDE, SIDE), eye=EYE, look=LOOK, fov=WIDE):
    """The basin of 4.1, wider, with a spout for each fountain."""
    square(t, eye, look, fov)
    t.do('remove Spout')
    t.put('Rim', scale=(6., 6., .28)).put('Pool', scale=(5.62, 5.62, .28))
    for i, y in enumerate(spouts):
        shape(t, f'Spout{i}', TUBE, (0, y, 40), scale=(.24, .24, .46), Color=(.21, .22, .24), Metallic=0., Roughness=.6)
    return t


def pair(t, name='Duet', left=None, right=None, side=SIDE, left_curve=None, right_curve=None, kind='linear', fades=False):
    """MyFountain (yellow, left) and Fountain (white, right) in one system."""
    mine(t, 'MineFade' if fades else 'Mine', fades)
    t.fx('new', name)
    emitter(t, name, 'MyFountain', material='@MineFade' if fades else '@Mine', moved='true', move=(0., -side, 0.), **{**STREAM, **(left or {})})
    emitter(t, name, 'Fountain', seed=3, moved='true', move=(0., side, 0.), size_min=9., size_max=17., **(right or {}))
    for emitter_, points in (('MyFountain', left_curve), ('Fountain', right_curve)):
        if points:
            curve(t, name, emitter_, points, kind)
    return t.fx('compile', name)


def turns(delay=1.):
    return dict(left=dict(loop='Once', seconds=1.), right=dict(loop='Once', seconds=2., delayed='true', delay=delay))


# --- takes ----------------------------------------------------------------------------------------------

def duet(t):           # 1, 2, 47, 48: the finished fountain, twice (0-299, 300-599)
    pond(t)
    pair(t, **turns(), left_curve=UP_DOWN, right_curve=UP_DOWN, kind='cubic', fades=True)
    run(t, 0., 'Duet').fx('watch', 'Jet')
    path(t, EYE, (-795., 10., 240.), 5., LOOK, ease=linear)
    t.fx('restart', 'Jet')
    path(t, (-795., 10., 240.), (-790., 70., 240.), 5., LOOK, ease=linear)


def hanging(t):        # 5, 6: white dust next to the yellow fountain (0-239), blue and larger (240-599)
    square(t)
    mine(t)
    for name, changes in (('Dust', False), ('Blue', True)):
        t.fx('new', name)
        emitter(t, name, 'MyFountain', material='@Mine', **STREAM)
        t.fx('emitter', name, 'Hanging', HANGING).fx('seed', name, 'Hanging', 5)
        if changes:
            for key, value in (('Sprite_Size_Mode', 'Random_Uniform'), ('Uniform_Sprite_Size_Min', 10.), ('Uniform_Sprite_Size_Max', 30.), ('Color', (.05, .25, 1., 1.))):
                t.fx('value', name, 'Hanging', 'ParticleSpawnScript', 'InitializeParticle', key, value)
        t.fx('compile', name)
    run(t, 3., 'Dust', 'Dust', at=(0., 0., 64.))
    t.hold(4.)
    t.do('remove Dust')
    run(t, 3., 'Blue', 'Blue', at=(0., 0., 64.))
    t.hold(6.)


def apart(t):          # 7-9: both at the same place (0-179), then at both sides (180-539)
    pond(t, spouts=(0.,))
    pair(t, 'One', side=0.)
    pair(t, 'Two')
    run(t, 2.5, 'One', 'One')
    t.hold(3.)
    t.do('remove One', 'remove Spout0')
    for i, y in enumerate((-SIDE, SIDE)):
        shape(t, f'Spout{i + 1}', TUBE, (0, y, 40), scale=(.24, .24, .46), Color=(.21, .22, .24), Metallic=0., Roughness=.6)
    run(t, 2.5, 'Two', 'Two')
    t.hold(6.)


def timed(delay, seconds):  # 10-17: one second of yellow, then two seconds of white
    def take(t):
        pond(t)
        pair(t, **turns(delay))
        run(t, 0., 'Duet').fx('watch', 'Jet')
        t.hold(seconds)
    return take


def white(points, kind='linear', seconds=5.):      # 18-26: the white fountain with one curve or another; the same drops every time
    def take(t):
        square(t, eye=(-620., -40., 230.), look=(0., 0., 205.))
        t.fx('new', 'White')
        emitter(t, 'White', 'Fountain', seed=3, size_min=11., size_max=19.)
        if points:
            curve(t, 'White', 'Fountain', points, kind)
        t.fx('compile', 'White')
        run(t, 2.5, 'White').fx('watch', 'Jet')
        t.hold(seconds)
    return take


DRIFT = dict(gravity=False, velocity='In Cone', angle=0., drag=0., size_min=74., size_max=74., radius=.1)


def lives(t):          # 20, 21: one drop that lives two seconds (left), one that lives four (right); both are born at 240 and 480
    pond(t)
    t.fx('new', 'Lives')
    for i, (name, y, life) in enumerate((('Two', -SIDE, 2.), ('Four', SIDE, 4.))):
        emitter(t, 'Lives', name, seed=5 + i, living='Direct Set', life=life, moved='true', move=(0., y, 40.), rate=1 / life, slow=180. / life, fast=180. / life, **DRIFT)
        curve(t, 'Lives', name, (0, 1, 1, 0))
    t.fx('compile', 'Lives')
    run(t, 0., 'Lives').fx('watch', 'Jet')
    t.hold(12.2)


def goal(t):           # 18: one drop that appears, is brightest in the middle and is gone again (born at 240, 480)
    square(t, eye=(-620., -40., 230.), look=(0., 0., 205.))
    t.fx('new', 'Goal')
    emitter(t, 'Goal', 'One', seed=5, living='Direct Set', life=4., moved='true', move=(0., 0., 40.), rate=.25, slow=55., fast=55., **DRIFT)
    curve(t, 'Goal', 'One', UP_DOWN, 'cubic')
    t.fx('compile', 'Goal')
    run(t, 0., 'Goal').fx('watch', 'Jet')
    t.hold(12.)


def growing(amount=0., second=False):      # 30, 39-41: the size stays, grows at every update, grows by the second
    def take(t):
        square(t)
        mine(t)
        t.fx('new', 'Grow')
        emitter(t, 'Grow', 'MyFountain', material='@Mine', rate=45., size_min=20., size_max=20.)
        if amount:
            t.fx('grow', 'Grow', 'MyFountain', float(amount), *(['second'] if second else []))
        t.fx('compile', 'Grow')
        run(t, 2.5, 'Grow').fx('watch', 'Jet')
        t.hold(5.)
    return take


def placed(t):         # 42: the empty basin (0-89), then the system lies in it: it plays once and stops
    pond(t, eye=(-1150., -420., 420.), look=(0., 0., 190.))
    pair(t, **turns(), right_curve=UP_DOWN, kind='cubic')
    t.hold(1.5)
    t.fx('place', 'Jet', 'Duet', 0., 0., 64.)
    path(t, (-1150., -420., 420.), (-1200., 60., 400.), 6.5, (0., 0., 190.), ease=linear)


def twins(t):          # 44: two of the same system: by chance (0-209), determinism on (210-419), another offset on the right (420-629)
    pond(t)
    for name, fixed in (('Chance', False), ('Fixed', True)):
        t.fx('new', name)
        t.fx('emitter', name, 'Fountain', '/Niagara/DefaultAssets/Templates/Emitters/Fountain.Fountain')
        if fixed:
            t.fx('seed', name, 'Fountain', 7)
        for key, value in (('rate', 40.), ('size_min', 11.), ('size_max', 19.)):
            t.fx('value', name, 'Fountain', *VALUES[key].split(), value)
        t.fx('compile', name)
    for system, offset in (('Chance', 0), ('Fixed', 0), ('Fixed', 23)):
        for i, y in enumerate((-SIDE, SIDE)):
            t.do(f'remove Twin{i}') if system == 'Fixed' else None
            t.fx('place', f'Twin{i}', system, 0., y, 64.)
        if offset:
            t.do(f'set Twin1.NiagaraComponent.RandomSeedOffset {offset}')
        t.settle(8).fx('restart', 'Twin0').fx('restart', 'Twin1').settle(130)
        t.hold(3.5)


def answer(t):         # 46: two seconds of waiting, the top of the curve early
    pond(t)
    pair(t, **turns(2.), right_curve=EARLY)
    run(t, 0., 'Duet').fx('watch', 'Jet')
    t.hold(6.)


TAKES = {'4.2-duet': duet, '4.2-hanging': hanging, '4.2-apart': apart, '4.2-turns': timed(1., 5.5), '4.2-empty': timed(2.75, 6.8), '4.2-fall': white(None), '4.2-zero': white(FLAT, seconds=3.),
         '4.2-linear': white(UP_DOWN), '4.2-cubic': white(UP_DOWN, 'cubic'), '4.2-early': white(EARLY), '4.2-lives': lives, '4.2-goal': goal, '4.2-small': growing(), '4.2-grow': growing(1.),
         '4.2-second': growing(40., True), '4.2-placed': placed, '4.2-twins': twins, '4.2-answer': answer}
