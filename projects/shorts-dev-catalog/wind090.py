"""Leaf motion on a horizontal plane. Scene units are metres and seconds.
These are chosen teaching fields, not observations of a game's internal physics.
"""
from math import floor, hypot, isfinite, pi, sin
from functools import lru_cache

FAN=(-3.,0.)
NEAR=(-1.,0.)
SHADE=(1.,0.)
CLEAR=(.2,2.4)
OUTSIDE=(3.,0.)
HALF_WIDTH=1.
RADIUS=5.


def delay(x, stagger=True):
    """A wave reaches the next plant 0.25 s after crossing a metre."""
    return (x+3.)/4. if stagger else 0.


def bend(x, time, stagger):
    pulse=(time-delay(x,stagger))/.85
    return sin(pi*pulse)**2 if 0.<pulse<1. else 0.


def wind_shadow(point):
    """Test the straight path from FAN to a leaf, on the wall at x=0."""
    x,z=point
    if x<0:return False
    u=-FAN[0]/(x-FAN[0])
    return abs(FAN[1]+(z-FAN[1])*u)<=HALF_WIDTH


def fan_at(point, masked, radius=RADIUS):
    x,z=point
    d=hypot(x-FAN[0],z-FAN[1])
    if d>radius or (masked and wind_shadow(point)):return 0.,0.
    return 1.,0.


# Values are sampled before animation. Use a dense grid of horizontal velocities.
DENSITY=4
LIMIT_X=5
LIMIT_Z=4

def design(x,z):
    # Opposite deflections split the stream at the wall, then gently converge.
    # Ease down to a stop on the very centre line nearest the wall.
    side=1 if z>=0 else -1
    if abs(z)<1.25 and abs(x)<=.25:
        return 0.,0.
    if abs(z)<.1 and x<0:
        return min(1.8,max(0.,(-x-.25)*1.3)),0.
    if -2.75<=x<-.25 and abs(z)<1.8:
        return (.32 if abs(z)<1.25 and x>=-1.25 else 1.3),side*1.55
    if x>.5 and abs(z)>1.:
        return 1.8,-side*.65
    return 1.8,0.


@lru_cache(maxsize=1)
def bake():
    return tuple(tuple(design(x/DENSITY,z/DENSITY)
         for x in range(-LIMIT_X*DENSITY,LIMIT_X*DENSITY+1))
         for z in range(-LIMIT_Z*DENSITY,LIMIT_Z*DENSITY+1))


def at(point):
    """Bilinear lookup at the leaf's position, without another field solve."""
    x,z=point
    if not all(map(isfinite,point)):raise ValueError('Nonfinite leaf position')
    if abs(x)>LIMIT_X or abs(z)>LIMIT_Z:return (0.,0.)
    gx=(x+LIMIT_X)*DENSITY
    gz=(z+LIMIT_Z)*DENSITY
    rows=bake()
    i=min(floor(gx),len(rows[0])-2)
    j=min(floor(gz),len(rows)-2)
    a,b=gx-i,gz-j
    return tuple(sum(rows[j+v][i+u][axis]*wx*wz for v,wz in enumerate((1-b,b))
                     for u,wx in enumerate((1-a,a))) for axis in (0,1))


def path(start,frames,rate=60):
    """Advance paper tracers with one midpoint step per tick."""
    if type(frames)!=int or frames<0 or rate<=0:raise ValueError('Bad clock')
    x,z=start
    points=[(x,z)]
    for _ in range(frames):
        vx,vz=at((x,z))
        vx,vz=at((x+vx/(2*rate),z+vz/(2*rate)))
        x+=vx/rate
        z+=vz/rate
        points.append((x,z))
    return points
