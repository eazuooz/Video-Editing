"""Checkpoint and restore a toy ball puzzle at the same 60 ticks as the movie."""
from math import dist, sin, cos, pi
from random import Random
from rewind084 import History, pack

HZ = 60
UNITS = 1200
PAD = 480
SENSOR = (0, PAD + 3*UNITS)
RADIUS = 300
LAST = 180


def trajectory(launch=6):
    """The pad absorbs the ball on landing. A ring latches on the first hit."""
    if type(launch) is not int or launch not in (5, 6):
        raise ValueError("Only the normal jump and the shorter jump are defined")
    hit = -1
    for tick in range(LAST+1):
        t = min(tick, launch*20)
        x = -4*UNITS + 80*t
        y = PAD + 20*launch*t - t*t
        vx, vy = (4*UNITS, launch*UNITS - 120*t) if t < launch*20 else (0, 0)
        if hit == -1 and dist((x,y), SENSOR) <= RADIUS:
            hit = tick
        yield (x,y,vx,vy,hit)


def gate(tick, contact):
    if contact == -1:
        return 0.
    elapsed = max(0., min(1., (tick-contact)/36))
    return elapsed*elapsed*(3.-2.*elapsed)


def sparks(tick, contact, seed=84):
    """Decorative only. Recreate from elapsed time, a seed and fixed settings."""
    if contact == -1 or not contact <= tick < contact + 28:
        return ()
    rng = Random(seed)
    age = (tick-contact)/HZ
    particles = []
    for _ in range(12):
        angle = rng.uniform(0,2*pi)
        speed = rng.uniform(1.3,3.6)
        particles.append((speed*cos(angle)*age, SENSOR[1]/UNITS + speed*sin(angle)*age - 3*age*age))
    return tuple(particles)


def audit():
    states = list(trajectory())
    other = list(trajectory(5))
    data = pack(states)
    log = History(data)
    assert log.period == 2*HZ
    for i in reversed(range(len(states))):
        assert log.at(i) == states[i]
    # Only the two end positions, with no knowledge of the contact, are available.
    lo, hi = states[30][:2], states[90][:2]
    chord = [tuple(a + (b-a)*k//60 for a,b in zip(lo,hi)) for k in range(61)]
    assert not any(dist(p,SENSOR) <= RADIUS for p in chord)
    assert states[60][:2] == SENSOR and states[-1][-1] == 57 and other[-1][-1] == -1
    assert gate(90, states[90][-1]) > .95 and gate(90,other[90][-1]) == 0
    plain = len(states)*len(states[0])*4
    # The plain array can seek by multiplication. Only the packed form needs an index.
    return dict(ticks=len(states), full=plain, packed=len(data), indexBytes=len(states)*4,
                checkpoints=list(range(0,len(states),log.period)), hit=states[-1][-1],
                lowerLaunchHit=other[-1][-1], height=states[60][1]/UNITS,
                chordHeight=chord[30][1]/UNITS, exactTicks=len(states),
                units=UNITS, fields=['x','y','vx','vy','firstContact'], motionOnly=True)
