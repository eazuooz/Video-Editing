"""An original 1 kg point load on a taut, massless line. SI, +Y up.

Angle a is measured from downward towards +X. Rope length L and horizontal
support P are prescribed by a motor. The pivot height H is fixed. Air drag,
collisions and the loose line after detachment are outside this model.
Release adds no impulse. Freeze at the first crossing of the y=0 measuring
plane, keeping the incoming velocity. This is not a landing simulation.
"""
from functools import lru_cache
from math import atan2, ceil, cos, sin, sqrt
from typing import NamedTuple

HZ,END=60,160
G,H=9.81,4.2
START,FINISH=6,66
TARGET,TOL=5.,.15
MENU=(0.,.25,.50,.75)
ANGLE=atan2(4,3)


class Rig(NamedTuple):
    length:float=3.
    pin:float=0.
    angle:float=-ANGLE
    drop:int=66
    wind:float=0.
    rail:float=0.


# Only "otherHook" reverses the initial angle. It keeps the SAME cargo position.
BASE=Rig()
RIGS=dict(manual=BASE,short=Rig(length=2.),otherHook=Rig(pin=-4.8,angle=ANGLE),
          early=Rig(drop=36),late=Rig(drop=120),reel=Rig(wind=.75),
          rail=Rig(rail=.75),winding=Rig(wind=.75,drop=36))
CASES=(*RIGS,'auto')


def _motor(r,t):
    """A smooth one-second command. Speed and acceleration vanish at both ends."""
    duration=(FINISH-START)/HZ
    q=min(1.,max(0.,(t-START/HZ)/duration))
    s=q**3*(10+q*(-15+6*q))
    d=30*q*q*(1-q)**2/duration
    dd=60*q*(1-q)*(1-2*q)/duration**2
    return (r.pin+r.rail*s,r.rail*d,r.rail*dd,r.length-r.wind*s,-r.wind*d,-r.wind*dd)


def _rates(r,t,a,w):
    # Tangential and inward projections of m*x'' = gravity + tension.
    _,_,p2,L,dL,L2=_motor(r,t)
    if L<=0:
        raise ValueError('Nonpositive line length')
    accel=(-G*sin(a)-p2*cos(a)-2*dL*w)/L
    tension=G*cos(a)-p2*sin(a)+L*w*w-L2
    if tension<=0:
        raise ValueError('The prescribed motion would require a slack-line model')
    return w,accel,tension


@lru_cache(None)
def _path(r,sub=4):
    """RK4 at 240 Hz, sampled at 60 Hz. Check tautness at all stages."""
    h=1/(HZ*sub)
    a,w=r.angle,0.
    points=[]
    for n in range(r.drop*sub+1):
        t=n*h
        u,v,T=_rates(r,t,a,w)
        if n%sub==0:
            points.append((a,w,T))
        if n==r.drop*sub:
            break
        b,c,_=_rates(r,t+h/2,a+u*h/2,w+v*h/2)
        d,e,_=_rates(r,t+h/2,a+b*h/2,w+c*h/2)
        f,g,_=_rates(r,t+h,a+d*h,w+e*h)
        a+=h*(u+2*b+2*d+f)/6
        w+=h*(v+2*c+2*e+g)/6
    return tuple(points)


def _attached(r,k):
    a,w,T=_path(r)[k]
    p,dp,_,L,dL,_=_motor(r,k/HZ)
    # Tangent relative to the support plus radial winding speed plus rail speed.
    x,y=p+L*sin(a),H-L*cos(a)
    vx=dp+dL*sin(a)+L*w*cos(a)
    vy=-dL*cos(a)+L*w*sin(a)
    return dict(x=x,y=y,vx=vx,vy=vy,pinX=p,pinY=H,pinV=dp,length=L,lengthRate=dL,
                angle=a,omega=w,tangent=L*w,tension=T)


def _end(r):
    s=_attached(r,r.drop)
    dt=(s['vy']+sqrt(s['vy']**2+2*G*s['y']))/G
    t=r.drop+dt*HZ
    x=s['x']+s['vx']*dt
    return dict(at=t,firstTick=ceil(t),x=x,y=0.,vx=s['vx'],vy=s['vy']-G*dt,
                inside=abs(x-TARGET)<=TOL)


def options():
    """Open-loop assistance, not an optimum over continuous controls.

    Predict four strokes before starting, preserving the manual release tick.
    Prefer the smaller stroke for an exact tie. No correction in flight.
    """
    return [dict(wind=v,x=_end(BASE._replace(wind=v))['x']) for v in MENU]


@lru_cache(None)
def _rig(case):
    if case=='auto':
        choice=min(options(),key=lambda c:(abs(c['x']-TARGET),c['wind']))
        return BASE._replace(wind=choice['wind'])
    if case not in RIGS:
        raise ValueError('Unknown experiment')
    return RIGS[case]


def release(case):
    """The last constrained state, immediately BEFORE detachment."""
    r=_rig(case)
    return dict(tick=r.drop,**_attached(r,r.drop))


def crossing(case):
    """Continuous instant of y=0, plus first display tick at or after it."""
    return _end(_rig(case))


def frame(case,tick):
    """Random access. Once detached, length and pin still describe motor commands
    only, not the distance to the load. Hide the line and hold the crossing pose.
    """
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a 60 Hz experiment tick')
    r=_rig(case)
    s=_attached(r,min(tick,r.drop))
    phase='swing'
    first=False
    if tick>=r.drop:
        phase='flight'
        end=_end(r)
        dt=(tick-r.drop)/HZ
        p,dp,_,L,dL,_=_motor(r,tick/HZ)
        s.update(x=s['x']+s['vx']*dt,y=s['y']+s['vy']*dt-G*dt**2/2,vy=s['vy']-G*dt,
                 pinX=p,pinY=H,pinV=dp,length=L,lengthRate=dL,
                 angle=None,omega=None,tangent=None,tension=0.)
        if tick>=end['firstTick']:
            phase='crossing'
            first=tick==end['firstTick']
            s.update(x=end['x'],y=0.,vy=end['vy'])
    return dict(case=case,tick=tick,phase=phase,attached=tick<r.drop,
                justReleased=tick==r.drop,justCrossed=first,**s)


def report():
    cases={}
    for name in CASES:
        r=_rig(name)
        s=release(name)
        end=crossing(name)
        cases[name]=dict(length=r.length,pinX=r.pin,startAngleRad=r.angle,wind=r.wind,rail=r.rail,drop=r.drop,
                         releaseXY=[round(s[k],6) for k in ('x','y')],
                         velocity=[round(s[k],6) for k in ('vx','vy')],
                         crossX=round(end['x'],6),crossTick=round(end['at'],6),inside=end['inside'])
    return dict(hz=HZ,end=END,gravity=G,pinY=H,commandTicks=[START,FINISH],planeY=0.,
                target=TARGET,tolerance=TOL,menu=list(MENU),cases=cases)
