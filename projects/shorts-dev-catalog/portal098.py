"""One open doorway on z=0. Positive x is the listener's right when facing +z.
An illustrative two-dimensional approximation, without reflections or wall transmission.
"""
from dataclasses import dataclass
from math import acos, atan2, cos, degrees, dist, isfinite, pi, radians, sin


@dataclass(frozen=True)
class Opening:
    left: float = 1.8
    right: float = 3.0

    def __post_init__(self):
        if not isfinite(self.left) or not isfinite(self.right) or self.left >= self.right:
            raise ValueError('A gap has to be open')

    def through(self, x):
        return self.left <= x <= self.right


@dataclass(frozen=True)
class Path:
    points: tuple
    metres: float
    bend: float
    bearing: float
    level: float
    cutoff: float
    pan: float

    def stereo(self):
        # Equal power, so a turn does not change the sum of squared channel gains.
        a = (1 + self.pan) * pi / 4
        return self.level * cos(a), self.level * sin(a)


KEYS = (0., 2.)
EAR = (0., -2.)
DOOR = Opening()


def hit_x(source, listener):
    """Crossing with an infinite zero-thickness partition, including its boundary."""
    a,b = source
    c,d = listener
    if b*d>0 or b==d:
        return None
    return a + (c-a)*b/(b-d)


def path(listener=EAR, source=KEYS, opening=DOOR, yaw=0):
    """Return the shortest permitted piecewise straight path and its direction of arrival.

    The final segment points back to the visible edge. If the direct segment goes through
    the opening, no edge is inserted. All audio parameters below are choices for the demo.
    """
    if any(not isfinite(t) for t in (*source, *listener, yaw)) or dist(source,listener)==0:
        raise ValueError('Need two distinct finite positions')
    x=hit_x(source,listener)
    if any(z==0 and not opening.through(xx) for xx,z in (source,listener)):
        raise ValueError('A point inside the wall is invalid')
    if x is None or opening.through(x):
        nodes=(source,listener)
        turn=0.
    else:
        edge=(min(opening.right,max(opening.left,x)),0.)
        nodes=(source,edge,listener)
        p,q=dist(source,edge),dist(edge,listener)
        u=(dist(source,listener)**2-p*p-q*q)/(2*p*q)
        turn=degrees(acos(max(-1,min(1,u))))
    metres=sum(dist(a,b)for a,b in zip(nodes,nodes[1:]))
    dx,dz=(a-b for a,b in zip(nodes[-2],listener))
    theta=(degrees(atan2(dx,dz))-yaw+180)%360-180
    pan=sin(radians(theta))
    gain=min(1.,dist(KEYS,EAR)/metres)
    cutoff=16000.*(820./16000.)**min(1.,turn/90.)
    return Path(nodes,metres,turn,theta,gain,cutoff,pan)


def approach(u):
    """Approach the near side of the doorway, then step through it."""
    if not 0<=u<=1:
        raise ValueError('Expected 0 to 1')
    if u <= .5:
        return 4.2*u, -2.+1.6*u
    return 2.1+.6*(u-.5), -1.2+4.4*(u-.5)


def wavefront(hz, width=1.2, speed=343.):
    """Fraunhofer far-field amplitude of an ideal uniform slit, for comparison only."""
    if not all(isfinite(t) and t>0 for t in (hz,width,speed)):
        raise ValueError('Invalid wave or width')
    length=speed/hz
    def directional(deg):
        q=pi*width/length*sin(radians(deg))
        return 1. if abs(q)<1e-10 else abs(sin(q)/q)
    return length,[directional(deg) for deg in range(-90,91)]
