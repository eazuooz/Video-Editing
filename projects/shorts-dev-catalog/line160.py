"""Original 2-D camping line in SI units. 60 Hz, positive Y up.

Equal free masses, a pinned first knot and a circular rail cross-section.
A bendable line is approximated with fixed-distance links, even in
compression. No bending stiffness, self-contact, friction or swept collision
test. KEEP damps the preceding displacement once per tick. All errors
are measured after projection at the sampled instant. Gravity and contact
without spacing are diagnostic ablations; show their first 24 ticks only.
"""
from math import hypot
from functools import lru_cache

HZ,END=60,180
G,KEEP=9.81,.98
COUNT,STEP=13,.25
PIN=(0.,3.70)
RAIL=(1.30,3.)
BAR,RADIUS=.28,.04
CLEAR=BAR+RADIUS
PASSES=16
CASES=('gravity','length','contact','one','knots','alternate')


def _unit(x,y,default=(1.,0.)):
    d=hypot(x,y)
    return (x/d,y/d,d) if d else (*default,0.)


def spacing(a,b,fixed=False):
    """Project one link onto the prescribed length, keeping a fixed if requested."""
    x,y,d=_unit(b[0]-a[0],b[1]-a[1])
    move=(d-STEP)/(1 if fixed else 2)
    return (a if fixed else (a[0]+move*x,a[1]+move*y),
            (b[0]-move*x,b[1]-move*y))


def nearest(a,b):
    """Parameter and offset of the nearest point on the finite link to the rail axis."""
    dx,dy=b[0]-a[0],b[1]-a[1]
    x,y=a[0]-RAIL[0],a[1]-RAIL[1]
    size=dx*dx+dy*dy
    t=max(0.,min(1.,-(dx*x+dy*y)/size)) if size else 0.
    return t,x+t*dx,y+t*dy


def outside(a,b,fixed=False):
    """Push the closest material point out. The closest parameter can then change."""
    t,dx,dy=nearest(a,b)
    x,y,d=_unit(dx,dy)
    if d<1.e-12:
        # At the axis, choose a link normal pointing up (or right in a tie).
        x,y,_=_unit(a[1]-b[1],b[0]-a[0],(0.,1.))
        if y<0 or (not y and x<0):
            x,y=-x,-y
    if d>=CLEAR:
        return a,b
    if fixed and hypot(a[0]-RAIL[0],a[1]-RAIL[1])<CLEAR:
        raise ValueError('Pin inside rail')
    # A collapsed free link has two co-located ends. Translate both equally,
    # rather than pushing just one arbitrary endpoint out of the rail.
    if a[0]==b[0] and a[1]==b[1] and not fixed:
        t=.5
    wa=0 if fixed else 1-t
    denom=wa*wa+t*t
    if denom==0:
        return a,b
    k=(CLEAR-d)/denom
    return ((a[0]+x*k*wa,a[1]+y*k*wa),(b[0]+x*k*t,b[1]+y*k*t))


def metrics(points):
    """Measure actual spans, including clearance between knots."""
    lengths=[]
    closest=[]
    for a,b in zip(points,points[1:]):
        lengths.append(hypot(b[0]-a[0],b[1]-a[1]))
        t,x,y=nearest(a,b)
        closest.append(hypot(x,y))
    if not closest:
        raise ValueError("A link needs two points")
    index=closest.index(min(closest))
    t,x,y=nearest(points[index],points[index+1])
    gap=closest[index]-CLEAR
    return dict(length=sum(lengths),maxError=max(abs(v-STEP) for v in lengths),
                gap=gap,penetration=max(0.,-gap),link=index,fraction=t,
                nearest=[RAIL[0]+x,RAIL[1]+y],
                knotPenetration=max(0.,CLEAR-min(hypot(p[0]-RAIL[0],p[1]-RAIL[1]) for p in points)))


def _pass(points,project):
    for i in range(len(points)-1):
        points[i],points[i+1]=project(points[i],points[i+1],fixed=i==0)


@lru_cache(None)
def _track(case):
    if case not in CASES:
        raise ValueError('Unknown rope trial')
    p=tuple((PIN[0]+i*STEP,PIN[1]) for i in range(COUNT))
    path=[p]
    prev=p
    for _ in range(END):
        q=[PIN]+[(x+KEEP*(x-u),y+KEEP*(y-v)-G/HZ**2)
                 for (x,y),(u,v) in zip(p[1:],prev[1:])]
        for _sweep in range(1 if case in ('gravity','one') else PASSES):
            if case not in ('gravity','contact'):
                _pass(q,spacing)
            if case in ('one','alternate','contact'):
                _pass(q,outside)
            elif case=='knots':
                for i in range(1,COUNT):
                    q[i]=outside(q[i],q[i])[0]
        prev,p=p,tuple(q)
        path.append(p)
    return tuple(path)


def frame(case,tick):
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Invalid experiment tick')
    p=_track(case)[tick]
    return dict(case=case,tick=tick,points=[list(v) for v in p],**metrics(p))


def corner(stage):
    """A separate magnified link beside a round rail, sampled by solver stage.

    Stage 0 is already 25 cm long. Odd stages resolve contact. Even stages
    restore spacing. This is NOT an extra physical clock or a moving pin.
    """
    if type(stage)!=int or not 0<=stage<=2*PASSES:
        raise ValueError('Invalid correction stage')
    a=(RAIL[0]-.15,RAIL[1]+.44)
    b=(RAIL[0],RAIL[1]+.24)
    for k in range(stage):
        a,b=(outside if k%2==0 else spacing)(a,b,fixed=True)
    return dict(stage=stage,action='start' if not stage else 'outside' if stage%2 else 'spacing',
                points=[list(a),list(b)],**metrics((a,b)))


def report():
    """Small SI readout. Retrieve unrounded coordinates via frame and corner."""
    def readout(r):
        return {k:round(r[k],10) for k in ('length','maxError','penetration','knotPenetration')}
    run=[frame('alternate',t) for t in range(END+1)]
    return dict(hz=HZ,end=END,gravity=G,retainedDisplacement=KEEP,points=COUNT,
                pin=list(PIN),spacing=STEP,rest=(COUNT-1)*STEP,passes=PASSES,
                rail=list(RAIL),railRadius=BAR,lineRadius=RADIUS,
                firstNearTick=next(r['tick'] for r in run if r['gap']<=1e-6),
                nearTolerance=1e-6,at24={k:readout(frame(k,24)) for k in CASES},
                at60={k:readout(frame(k,60)) for k in ('one','alternate')},
                corner={str(i):readout(corner(i)) for i in (0,1,2,4,8,16,32)},
                alternatePeaks={k:round(max(r[k] for r in run),10)
                                for k in ('maxError','penetration')},
                endFreeXY=[round(v,8) for v in run[-1]['points'][-1]])
