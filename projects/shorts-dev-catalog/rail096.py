"""Independent cart examples. Distances are metres, time is in seconds."""
from dataclasses import dataclass
from math import cos, sin, pi, isfinite

RADIUS = .32
LOOP = 2*pi*RADIUS
HALF_AXLE = .61
HALF_BASE = .95


def track(s, curvature=0.):
    """Arc length, never a chord. The tangent gives the heading in radians."""
    if not isfinite(s) or not isfinite(curvature):
        raise ValueError('Invalid arc')
    if curvature == 0:
        return s,0.,0.
    theta=curvature*s
    return sin(theta)/curvature,2*sin(theta/2)**2/curvature,theta


def roll(s, radius=RADIUS):
    if not isfinite(radius) or radius<=0 or not isfinite(s):
        raise ValueError('Invalid wheel')
    return s/radius


@dataclass(frozen=True)
class Cart:
    distance: float
    centre: tuple
    angle: float
    visible: bool


def drive(s, *, visible=True, animate=True, curvature=0.):
    # Position always comes from the path in this example.
    return Cart(s,track(s,curvature),roll(s) if animate else 0.,visible)


def floor(x):
    """A single smooth raised section starts at 0 and ends at 2."""
    if 0.<x<2.:
        return .18*(1-cos(pi*x))
    return 0.


def supports(x):
    return tuple(floor(x+off) for off in (-HALF_BASE,HALF_BASE))


def ride(ticks, hz=60):
    """Compare direct following with two independent damped vertical supports."""
    if type(ticks) is not int or ticks < 0 or type(hz) is not int or hz < 60:
        raise ValueError('Invalid ride parameters')
    height=[0.,0.]
    velocity=[0.,0.]
    for tick in range(ticks+1):
        # Reach the flat at x=3.2 after two seconds, then stop.
        x=min(tick/hz,2.)*2.6-2.
        contact=supports(x)
        for j,z in enumerate(contact):
            acc=144*(z-height[j])-8*velocity[j]
            velocity[j]+=acc/hz
            height[j]+=velocity[j]/hz
        yield x,contact,tuple(height)


def push(t, mass, force, *, touching=True):
    """Ideal level track. The specified net force is applied only on contact."""
    if not all(map(isfinite,(t,mass,force))) or t<0 or mass<=0:
        raise ValueError('Invalid push parameters')
    acceleration=force/mass if touching else 0.
    distance=.5*acceleration*t*t
    return distance,acceleration*t,roll(distance)
