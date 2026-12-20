"""Original teddy swing teaching model. Metres, +x right, +y up, +z forward.

A fixed-size overhead latch is selected before release. The load is a point
pendulum with a 25 cm clearance envelope. The visible cord may change length.
A trial with negative clearance is a failed design, not a collision solver.
These are invented rules, not a reconstruction of any commercial game.
"""
from functools import lru_cache
from math import atan2, cos, degrees, dist, hypot, sin
from typing import NamedTuple


HZ,END,G=60,105,9.81
START=(0.,2.,0.)
RADIUS=.25
HALF=.20
SLOPE=.30
RAYS=tuple(range(-3,4))
PITCH=degrees(atan2(4,3))


def box(depth):
    """Translate the same 40 cm cube along the same viewing direction."""
    if type(depth)!=int or depth not in (1,3):
        raise ValueError('Expected the near or far latch')
    return [2.2*depth/3,2+4*depth/3,float(depth)]


def ray(depth,j):
    """Closed-box slab test. Rays have uniform screen slopes, not equal angles."""
    c=box(depth)
    if type(j)!=int or j not in RAYS:
        raise ValueError('Unknown ray')
    direction=(j*SLOPE,4/3,1.)
    enter,exit=0.,float('inf')
    for origin,centre,s in zip(START,c,direction):
        if not s:
            if abs(centre-origin)>HALF:
                exit=-1.
            continue
        a=(centre-HALF-origin)/s
        b=(centre+HALF-origin)/s
        enter=max(enter,min(a,b))
        exit=min(exit,max(a,b))
    def at(z):
        return [a+z*d for a,d in zip(START,direction)]
    return dict(ray=j,plane=at(depth),hit=at(enter) if enter<=exit else None)


def candidates():
    """One point per near-facing face of the far latch. Higher scores win."""
    centre=box(3)
    result=[]
    for j,name in enumerate(('inner','underside','front')):
        p=centre.copy()
        p[j]-=HALF
        x,y,z=p
        reach=dist(START,p)
        horizontal=hypot(x,z)
        pitch=degrees(atan2(y-START[1],horizontal))
        direction=50*z/horizontal
        length=30*max(0.,1-abs(reach-5)/5)
        tilt=20*max(0.,1-abs(pitch-PITCH)/45)
        result.append(dict(face=name,point=p,reach=reach,pitch=pitch,direction=direction,
                           length=length,tilt=tilt,score=direction+length+tilt))
    return sorted(result,key=lambda r:-r['score'])


LATCH=tuple(candidates()[0]['point'])


class Setup(NamedTuple):
    # Proportion of the side offset restored before release.
    side: float=0.
    mirrored: bool=False
    low: bool=False
    raiseBy: float=0.


CASES={
    'attached':Setup(1.),
    'left':Setup(1.,True),
    'straight':Setup(),
    'half':Setup(.5),
    'turn':Setup(1.),
    'low':Setup(low=True),
    'lift':Setup(low=True,raiseBy=1.5),
    'excess':Setup(low=True,raiseBy=7.25),
}


def anchors(case):
    if type(case)!=str or case not in CASES:
        raise ValueError('Unknown swing setup')
    rule=CASES[case]
    x,h,z=LATCH
    if rule.mirrored:
        x=-x
    # Isolate the height correction by moving the same latch down. No repick.
    if rule.low:
        h=2.75
    return (x,h,z),(x*rule.side,h+rule.raiseBy,z)


@lru_cache(maxsize=len(CASES))
def _arc(pivot):
    x,y,z=pivot
    r=hypot(x,z)
    length=dist(START,pivot)
    theta=atan2(r,y-START[1])
    omega=0.
    # Integrate theta'' = -(g/L) sin(theta) using RK4 at fixed 60 Hz.
    def accel(angle):
        return -G*sin(angle)/length
    samples=[]
    h=1/HZ
    for tick in range(END+1):
        u=length*sin(theta)
        v=length*cos(theta)
        p=(x-u*x/r,y-v,z-u*z/r) if tick else START
        speed=(-omega*v*x/r,omega*u,-omega*v*z/r)
        samples.append((p,speed,theta,omega))
        a=accel(theta)
        b=accel(theta+omega*h/2)
        c=accel(theta+(omega+a*h/2)*h/2)
        d=accel(theta+(omega+b*h/2)*h)
        theta+=h*(omega+h*(a+b+c)/6)
        omega+=h*(a+2*b+2*c+d)/6
    return samples


def frame(case,tick):
    """A direct seek into a fixed-pivot trial. Angle and angular speed in radians."""
    latch,pivot=anchors(case)
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a tick from 0 to 105')
    p,speed,theta,omega=_arc(pivot)[tick]
    length=dist(pivot,START)
    pull=G*cos(theta)+length*omega**2  # tension per unit mass, toward virtual centre
    acceleration=[pull*(b-a)/length for a,b in zip(p,pivot)]
    acceleration[1]-=G
    return dict(case=case,tick=tick,latch=list(latch),pivot=list(pivot),
                position=list(p),velocity=list(speed),angle=theta,omega=omega,
                pull=pull,acceleration=acceleration,
                length=length,visible=dist(latch,p),clearance=p[1]-RADIUS)


def report():
    def arc(case):
        latch,pivot=anchors(case)
        length=dist(START,pivot)
        bottom=(pivot[0],pivot[1]-length,pivot[2])
        # Analytic nadir and the first discrete sample at or beyond it differ.
        crossing=next(t for t,row in enumerate(_arc(pivot)) if row[2]<=0)
        unsafe=next((t for t,row in enumerate(_arc(pivot)) if row[0][1]<RADIUS),None)
        return dict(latch=list(latch),pivot=list(pivot),length=round(length,4),crossTick=crossing,
                    bottom=[round(n,4) for n in bottom],clearance=round(bottom[1]-RADIUS,4),
                    firstBelow=unsafe,shorterPct=round(100*(1-dist(latch,bottom)/dist(latch,START)),1),
                    visible=[round(dist(latch,p),4) for p in (START,bottom)])
    rays=[dict(depth=z,gap=round(z*SLOPE,2),hits=[i for i in RAYS if ray(z,i)['hit'] is not None])
          for z in (1,3)]
    scores=[dict(face=c['face'],point=c['point'],score=round(c['score'],2)) for c in candidates()]
    return dict(hz=HZ,end=END,g=G,unit='m',start=list(START),radius=RADIUS,
                boxSize=2*HALF,rays=rays,scores=scores,arcs={k:arc(k) for k in CASES},
                scope='Steering set before release. Fixed virtual length, variable drawn cord. No floor response.')
