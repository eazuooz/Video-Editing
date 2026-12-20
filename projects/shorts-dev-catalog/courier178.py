"""An authored postal automaton. Integer ticks and millimetres. No game or mocap data."""
from math import hypot, sin, cos, pi, sqrt

HZ=60
CASES=('hold','tween','sample','path','direct','blend','drift','lock','wide')
# Shoulder elevation, elbow bend, lateral pelvis offset. These are artist keys.
KEYS=((0,10,25,0),(30,75,83,86),(60,10,25,0))
TRACK=((0,10,25,0),(6,6,26,-24),(14,32,51,-13),(24,69,73,45),
       (30,75,83,86),(36,87,64,92),(45,44,80,66),(54,12,46,9),(60,10,25,0))
# Current shoulder and elbow (degrees), intended travel over the next second (mm).
CLIPS={'pause':(75,83,0),'east':(70,78,600),'west':(70,78,-600),'wave':(35,55,0)}


def score(angles,delta,key):
    a,b,d=CLIPS[key]
    return (angles[0]-a)**2+(angles[1]-b)**2+((d-delta)/10)**2


def find(angles,delta):
    if len(angles)!=2 or not -600<=delta<=600:
        raise ValueError('Unmeasured target')
    return min(CLIPS,key=lambda key:score(angles,delta,key))


def curve(points,t,stop=False):
    for a,b in zip(points,points[1:]):
        if a[0]<=t<b[0]:
            w=0 if stop else (t-a[0])/(b[0]-a[0])
            return [x+(y-x)*w for x,y in zip(a[1:],b[1:])]
    return list(points[-1][1:])


def knee(hip,ankle):
    x,y=hip
    dx,dy=ankle[0]-x,ankle[1]-y
    d=hypot(dx,dy)
    if not 0<d<=880:
        raise ValueError('Two 440 mm links cannot reach')
    off=sqrt(440**2-d*d/4)/d
    return (x+dx/2-dy*off,y+dy/2+dx*off)


def frame(case,t):
    if case not in CASES or type(t)!=int or not 0<=t<=60:
        raise ValueError('No such sample')
    a,b,h=curve(KEYS if case in ('hold','tween') else TRACK,t,case=='hold')
    if case=='wide':
        a+=22*sin(pi*t/60)
        b-=26*sin(pi*t/60)
    if case in ('direct','blend'):
        # Compare an abrupt switch to an eight-tick blend into the same entry.
        a,b,h=75,83,86
        if t>=30:
            w=1 if case=='direct' else min(1,(t-30)/8)
            a+=w*(CLIPS['east'][0]-75)
            b+=w*(CLIPS['east'][1]-83)
            h+=w*72
    if case in ('drift','lock'):
        h=120*min(1,t/36)
    x=round(h)
    foot=round(x) if case=='drift' else 0
    ankle=(foot+175,85)
    joint=knee((x+105,865),ankle)
    other=knee((x-105,865),(-175,85))
    r1,r2=a*pi/180,(a+b)*pi/180
    elbow=(x+200+320*sin(r1),1320-320*cos(r1))
    wrist=(elbow[0]+290*sin(r2),elbow[1]-290*cos(r2))
    # An independent query. Nothing here predicts the player's future inputs.
    dx=(0 if t<20 else -600 if t<40 else 600) if case=='path' else 600
    chosen=find((75,83),dx)
    return dict(arm=round(a),bend=round(b),hip=x,toe=foot+175,
                kneeX=round(joint[0]),kneeY=round(joint[1]),otherX=round(other[0]),
                otherY=round(other[1]),elbowX=round(elbow[0]),elbowY=round(elbow[1]),
                wristX=round(wrist[0]),wristY=round(wrist[1]),intent=dx,choice=chosen)


def report():
    return dict(hz=HZ,keys=len(KEYS),samples=len(TRACK),library=len(CLIPS),
                fromPose=[75,83],queryMm=[-600,0,600],
                selected=[find((75,83),v)for v in (-600,0,600)],
                blendTicks=8,ankleShiftMm=[frame(c,60)['toe']-frame(c,0)['toe']for c in ('drift','lock')],
                actorCapture=False,trainedModel=False)
