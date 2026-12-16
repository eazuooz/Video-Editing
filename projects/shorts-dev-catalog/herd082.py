"""Walking lanes for the 082 bridge experiment. Distances are in scene metres."""
from dataclasses import dataclass
from functools import lru_cache
from math import atan, degrees, hypot, copysign
from itertools import product

# Five columns and three rows. A sheep faces increasing z, across the river.
ORDER = tuple(product((1,0,-1),range(-2,3)))
X_STEP, Z_STEP = 1.62,1.32
START, END = -5.6,5.6
RIVER = 1.70
TURN = 4.15
STRAIGHT = 2.18
NARROW, WIDE, OPEN = 1.48,2.58,3.64
MARGIN = .28
LENGTH = .86
STRIDE = .44


def triangles(half):
    """Two banks joined by one plank deck. Adjacent triangles share full edges."""
    edges=(-5.,-half,half,5.)
    for bottom,top in [(-8.,-RIVER),(-RIVER,RIVER),(RIVER,8.)]:
        for a,b in zip(edges,edges[1:]):
            if bottom==-RIVER and (a < -half or b > half):
                continue
            yield (a,bottom),(b,bottom),(b,top)
            yield (a,bottom),(b,top),(a,top)


def ground(half,x,z):
    return abs(x)<=5 and abs(z)<=8 and (abs(z)>=RIVER or abs(x)<=half)


def direct(half,start,end):
    """Check the complete straight segment, including a gap between two valid endpoints."""
    if not all(ground(half,*p) for p in (start,end)):
        return False
    (x,z),(xx,zz)=start,end
    if min(z,zz)>=RIVER or max(z,zz)<=-RIVER:
        return True
    if zz==z:
        return True
    for bank in (-RIVER,RIVER):
        t=(bank-z)/(zz-z)
        if 0<=t<=1 and abs(x+(xx-x)*t)>half:
            return False
    return True


@lru_cache(None)
def trunk(half):
    a,b=(0.,START),(0.,END)
    if not direct(half,a,b):
        raise ValueError('No common straight route')
    return a,b


@lru_cache(None)
def lane(half,col):
    """Preserve reachable columns. Assign outer columns in order to free lanes."""
    if half not in (NARROW,WIDE,OPEN) or col not in range(-2,3):
        raise ValueError('Unknown experiment')
    x=col*X_STEP
    lo,hi=(x,-TURN),(x,TURN)
    limit=half-MARGIN
    if direct(limit,lo,hi):
        return x
    free=int(limit/X_STEP)
    edge=free*X_STEP
    step=(limit-edge)/(2-free)
    lane_x=copysign(edge+(abs(col)-free)*step,x)
    via=[lo,(lane_x,-STRAIGHT),(lane_x,STRAIGHT),hi]
    if not all(direct(limit,a,b) for a,b in zip(via,via[1:])):
        raise ValueError('Water on detour')
    return lane_x


@dataclass(frozen=True)
class Pose:
    row:int
    col:int
    x:float
    z:float
    yaw:float
    slot:float
    wet:bool
    detour:bool


def at(half,row,col,z):
    x0=col*X_STEP
    target=lane(half,col)
    u=min(1.,max(0.,(TURN-abs(z))/(TURN-STRAIGHT)))
    # Ease each turn. Zero slope on entry to and exit from the straight deck.
    x=x0+(target-x0)*u*u*(3-2*u)
    slope=(target-x0)*6*u*(1-u)/(TURN-STRAIGHT)
    if z>0:
        slope=-slope
    return Pose(row,col,x,z,degrees(atan(slope)),x0,
                not ground(half,x0,z),target!=x0 and abs(z)<TURN)


def formation(half,progress):
    if not 0<=progress<=1:
        raise ValueError('Movement must stay on the common route')
    (_,a),(_,b)=trunk(half)
    z0=a+(b-a)*progress
    return [at(half,row,col,z0+row*Z_STEP) for row,col in ORDER]


def counts(half,progress):
    poses=formation(half,progress)
    return sum(s.wet for s in poses),sum(s.detour for s in poses)


def travel(half,col,z):
    """Arc length, for gait phase with the same stride throughout a turn."""
    if not -7<=z<=7:
        raise ValueError("Gait outside measured course")
    return distance_table(half,col)[round(1000*(z+7))]


@lru_cache(None)
def distance_table(half,col):
    result=[0.]
    x=col*X_STEP
    for step in range(1,14001):
        new=at(half,0,col,step/1000-7).x
        result.append(result[-1]+hypot(new-x,.001))
        x=new
    return result
