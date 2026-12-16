"""Door study. World up +Y, hinge at (0,0,0), distances in metres."""
from math import cos, sin, pi, dist
from functools import lru_cache
from climb065 import lengths, PALM
from swing088 import knob, clearance, push, open_away

TRACK = .76
STOP = -.44
STEP = .34
SHOULDER = .17105
REACH = sum(lengths("R")[:2])+PALM


def ramp(t,a,b):
    u = min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3-2*u)


def foot(z, leg, stop=STOP):
    """Distance driven gait. Stance foot is fixed and swing foot clears the floor."""
    q = (z-stop)/STEP + leg
    phase = q % 2
    anchor = z + (.5-phase)*STEP
    lift = 0.
    if phase>1:
        anchor += 2*STEP*ramp(phase,1,2)
        lift = .11*sin(pi*(phase-1))**2
    return anchor,.055+lift


def mix(start,end,w):
    return tuple(a+w*(b-a) for a,b in zip(start,end,strict=True))


@lru_cache(None)
def physics(drag):
    return tuple(push(drag=drag))


def travel(mode,t):
    """Return forward displacement, door yaw, approach side and reach weight."""
    if mode in ('push','damped'):
        r=physics(1.15 if mode=='push' else 3.)[t]
        return r.z,r.angle,1,0.
    if mode in ('button','reverse','wrong'):
        side=1 if mode=='button' else -1
        a=open_away(1 if mode=='wrong' else side,min(1,max(0,(t-26)/70)))
        return -1.20+t/60,a,side,0.
    if mode in ('stop','far','miss','close'):
        end=STOP+{'far':-.26,'close':.28}.get(mode,0.)
        z=end-.74*(1-ramp(t,0,54))
        # Moving the leaf without moving the hand is a deliberately failed trial.
        a=open_away(1,ramp(t,79,150)) if mode=='miss' else 0.
        return z,a,1,ramp(t,54,78)
    if mode=='fixed':
        # An exact stop, then a short step in sync with the rising door angle.
        z=STOP-.74*(1-ramp(t,0,53))+.26*ramp(t,77,110)+1.51*ramp(t,111,180)
        return z,open_away(1,min(1,max(0,(t-78)/75))),1,ramp(t,53,77)*(1-ramp(t,94,110))
    if mode in ('moving','legs','slow'):
        speed=.6 if mode!='slow' else .30
        z=STOP+(t-66)*speed/60
        a=open_away(1,min(1,max(0,(t-66)/75)))
        w=ramp(t,39,66)*(1-ramp(t,79,100))
        return z,a,1,0. if mode=='legs' else w
    raise ValueError(mode)


def pose(mode,t):
    if type(t) is not int or not 0<=t<=180:
        raise ValueError(t)
    z,yaw,side,w=travel(mode,t)
    k=knob(yaw,side)
    rest=STOP+{'far':-.26,'close':.28}.get(mode,0.)
    stride=(z-rest)*pi/STEP
    root=.818-.014*cos(2*stride)
    shoulder=(TRACK+SHOULDER,root+.46973,z+.00358)
    # Target for the centre of the palm. The wrist sits 9 cm closer.
    point=knob(0) if mode=='miss' else k
    idle=(TRACK+.215,root+.013,z-.16*cos(stride)+.075)
    target=mix(idle,point,w)
    distance=dist(shoulder,target)
    palm=mix(shoulder,target,min(1.,REACH/distance))
    wrist=mix(shoulder,palm,1-PALM/dist(shoulder,palm))
    return dict(tick=t,mode=mode,side=side,angle=yaw,x=TRACK,z=z,hip=root,
                feet=[*foot(z,0,rest),*foot(z,1,rest)],weight=w,grip=list(k),
                palm=list(palm),wrist=list(wrist),error=dist(k,palm) if side>0 else -1.,
                free=clearance(TRACK,side*z,yaw),reach=dist(shoulder,k) if side>0 else -1.)
