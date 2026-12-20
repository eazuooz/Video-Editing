"""Festival drummer. Cue progress selects display ticks, never held actor ticks."""
from math import hypot,sqrt
import drum172 as model

MODEL=model.report()
BASE=(345,735)
SCALE=196
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
CLOCK=((0,18,24,42),(18,22,23,24),(21,23,24,26),(22,24,26,28),
       (24,26,28,29),(24,28,31,34),(34,34,44,52),(22,24,26,29),
       (22,24,28,34),(19,23,24,32),(32,34,38,44),(23,24,28,35),
       (0,16,18,24),(14,18,24,29),(17,24,29,30),(23,24,29,30),
       (0,20,24,36),(0,24,34,60))
TRIALS=('bare full','bare flash','bare flash','flash stop','flash stop',
        'stop recoil','stop recoil','recoil camera','recoil camera',
        'camera trail','camera trail','trail burst','burst full','miss full',
        'late full','late full','bare full','bare full')


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an experiment cue and integer progress 0..60')
    view=VIEWS[i]
    a,b=CLOCK[view-1][i%3:i%3+2]
    k=a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=k,trials=TRIALS[view-1].split())


def lens(view):
    # +X is stage right. A more oblique sight line exposes the depth miss.
    return (.60,.80,-.78) if view==14 else (.80,.60,-.38)


def project(row,j,r,point):
    c,s,ox=lens(row['view'])
    x,y,z=point
    dx,dy,dz=r['cameraOffset']
    return (646+SCALE*(c*(x-ox-dx)-s*(z-dz)),BASE[j]-SCALE*(y-.94-dy))


def arm(pivot,bulb):
    """Rigid two-link mechanical arm follows a grip on the prescribed handle."""
    shoulder=[-1.31,.86,pivot[2]]
    grip=[x+.26*(y-x) for x,y in zip(pivot,bulb)]
    dx,dy=grip[0]-shoulder[0],grip[1]-shoulder[1]
    d=hypot(dx,dy)
    if not .06<d<1.30:
        raise ValueError('Unreachable grip')
    h=(.62**2-.68**2+d*d)/(2*d)
    side=sqrt(.62**2-h*h)
    elbow=[shoulder[0]+(h*dx+side*dy)/d,shoulder[1]+(h*dy-side*dx)/d,grip[2]]
    return shoulder,elbow,grip


def state(row,j):
    case=row['trials'][j]
    f=model.frame(case,row['clock'])
    shoulder,elbow,grip=arm(f['pivot'],f['bulb'])
    # Flat arrays for Unity JsonUtility. The origin array stays empty before a hit.
    return dict(f,name=case,origin=f['origin'] or [],particles=sum(f['particles'],[]),
                shoulder=shoulder,elbow=elbow,grip=grip)


def sound_cues(case):
    """Authored onset metadata only. No audio or final edit timeline is implied."""
    return {k:t for k,t in model.schedule(case).items() if k in ('whoosh','drum')}


def poses():
    rows=[]
    for i in VIEWS:
        last=None
        for t in range(61):
            r=pose(i,t)
            if r['clock']!=last or t in (0,30,60):
                rows.append(r)
            last=r['clock']
    return rows
