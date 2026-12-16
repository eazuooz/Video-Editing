"""Motion matching on three original clips. Units are metres, seconds and radians.
+X is right, +Z forward, Y up. A foot is placed once for its stance.
"""
from math import sin, cos, radians, pi, floor, dist, sqrt
from functools import lru_cache
from dataclasses import dataclass

HZ = 60
STEP = 24
SPEED = .9
HALF_WIDTH = .108
ANKLE = .065
CLIPS = {'A': (0, 0), 'B': (90, 1), 'C': (75, 0)}


def smooth(u):
    u = min(1., max(0., u))
    return u*u*(3-2*u)


def mix(a, b, t):
    return tuple(x+t*(y-x) for x, y in zip(a, b, strict=True))


def route(degrees, frame):
    """An arc entered from a straight approach. No turn before frame zero."""
    time = frame / HZ
    if degrees == 0 or time <= 0:
        return 0., SPEED*time, 0.
    rate = radians(degrees)
    a = rate*time
    return SPEED*(1-cos(a))/rate, SPEED*sin(a)/rate, a


def contact(degrees, heel, side):
    x, z, a = route(degrees, heel)
    return x + side*HALF_WIDTH*cos(a), ANKLE, z - side*HALF_WIDTH*sin(a), a


def shoe(degrees, swap, tick, side):
    if side not in (-1, 1):
        raise ValueError(side)
    shift = STEP*((side == 1) ^ bool(swap))
    loop = 2*STEP
    anchor = loop*floor((tick-shift+STEP//2)/loop)+shift
    p = contact(degrees, anchor, side)
    if tick <= anchor+STEP//2:
        return p
    q = contact(degrees, anchor+loop, side)
    u = (tick-anchor-STEP//2)/STEP
    x, y, z, a = mix(p, q, smooth(u))
    return x, y+.12*sin(pi*u)**2, z, a


@dataclass(frozen=True)
class Frame:
    root: tuple
    left: tuple
    right: tuple
    phase: float


@lru_cache(None)
def sample(clip, tick):
    rate, swap = CLIPS[clip]
    x, z, a = route(rate, tick)
    phase = pi*(tick/STEP+swap)
    pelvis = .788+.011*cos(2*phase)
    return Frame((x, pelvis, z, a), shoe(rate, swap, tick, -1), shoe(rate, swap, tick, 1), phase)


def offset(foot, root):
    dx, dy, dz = (foot[i]-root[i] for i in range(3))
    a = root[3]
    return dx*cos(a)-dz*sin(a), dy, dz*cos(a)+dx*sin(a)


def features(clip, tick):
    current = sample(clip, tick)
    prev = sample(clip, tick-1)
    after = sample(clip, tick+1)
    pose = []
    for key in ('left','right'):
        pose.extend(offset(getattr(current,key), current.root))
        a = offset(getattr(prev,key),current.root)
        b = offset(getattr(after,key),current.root)
        # Velocity scaled to a tenth of a second, so all features have units of length.
        pose.extend(.1*HZ*(y-x)/2 for x,y in zip(a,b,strict=True))
    return tuple(pose)


def intent(degrees, tick=0):
    x,z,a = route(degrees,tick)
    future = []
    for advance in (30,60):
        x1,z1,a1 = route(degrees,tick+advance)
        u,_,v = offset((x1,0,z1),(x,0,z,a))
        future.extend((u,v,.2*sin(a1-a),.2*cos(a1-a)))
    return tuple(future)


def database():
    # One cycle of start poses sampled at 30 Hz. Keep the following motion for playback.
    return {(name,t):(features(name,t),intent(rate,t))
            for name,(rate,_) in CLIPS.items() for t in range(0,STEP*2,2)}


def rank(pose, target, db):
    def difference(row):
        stored, path = row
        feet = dist(stored,pose)
        route_error = dist(path,target)
        return feet,route_error,sqrt(feet**2+route_error**2)
    return sorted(((name,*difference(row)) for name,row in db.items()), key=lambda r:r[-1])


def choose(costs, playing, threshold=.04):
    if threshold < 0:
        raise ValueError('negative bias')
    best = min(costs,key=costs.get)
    return best if costs[best]+threshold < costs[playing] else playing


def align(name,start,tick):
    """Place a selected start at the outgoing root's horizontal origin and heading."""
    pivot=sample(name,start)
    pose=sample(name,start+tick)
    x,_,z,a=pivot.root
    def move(point):
        return (*offset(point,(x,0,z,a)),point[3]-a)
    return Frame(move(pose.root),move(pose.left),move(pose.right),pose.phase - 2*pi*round(pivot.phase/(2*pi)))


def transition(name,tick,blend=12,start=0):
    if type(tick)!=int or blend<0 or (name,start) not in INDEX:
        raise ValueError('invalid playback time')
    if tick<0:
        return sample('A',tick)
    new = align(name,start,tick)
    if tick>=blend:
        return new
    old = sample('A',tick)
    u = smooth(tick/blend)
    return Frame(mix(old.root,new.root,u), mix(old.left,new.left,u), mix(old.right,new.right,u),
                 old.phase+(new.phase-old.phase)*u)


INDEX=database()
