"""One transparent chute: coordinates are millimetres. No fluid solver implied."""
from math import sqrt
from functools import lru_cache

RADIUS=40
RANGE=105
LEVEL=0.8
GATE=24
# Four isolated columns of equal spheres: two over the removable gate.
CENTRES=(-180,-60,60,180)
GRAVITY=9810
BOUNCE=0.22


def density(distance2):
    return max(0.,1-distance2/RANGE**2)**2


def value(point,drops):
    x,y=point
    return sum(density((x-u)**2+(y-v)**2) for u,v in drops)


def pair(gap):
    if gap<0:
        raise ValueError("Do not overlap physical balls")
    offset=RADIUS+gap*.5
    centres=[[-offset,0.],[offset,0.]]
    mid=value((0,0),centres)
    return dict(drops=centres,gap=gap,mid=mid,linked=mid>=LEVEL)


def seam(frame):
    if type(frame)!=int or not 0<=frame<=120:
        raise ValueError("Need frames 0..120")
    return pair(abs(60-frame)*1.5)


@lru_cache(None)
def falling(t):
    if type(t)!=int or not 0<=t<=120:
        raise ValueError("Need frames 0..120")
    height=460.0
    speed=0.0
    hits=[]
    # Exact free flight until each collision with the lower shelf.
    remaining=max(0,t-GATE)/60
    while remaining>0:
        impact=(speed+sqrt(speed*speed+2*GRAVITY*(height-RADIUS)))/GRAVITY
        if remaining<impact:
            height+=speed*remaining-.5*GRAVITY*remaining**2
            break
        remaining-=impact
        hits.append(t/60-remaining)
        speed=BOUNCE*(GRAVITY*impact-speed)
        height=RADIUS
        if speed<30:
            break
    return height,tuple(hits)


def tank(frame,opened=True):
    height,hits=falling(frame if opened else 0)
    if type(frame)!=int or not 0<=frame<=120:
        raise ValueError("Need frames 0..120")
    return dict(drops=[[x,height if abs(x)==60 else 460.] for x in CENTRES],
                removed=opened and frame>=GATE, impacts=list(hits))


def report():
    return dict(radius=RADIUS,reach=RANGE,cutoff=LEVEL,release=GATE,
                lastSeparated=next(i for i in range(61) if seam(i)['linked'])-1,
                close=pair(0),apart=pair(90),chute=tank(120),closed=tank(120,False))
