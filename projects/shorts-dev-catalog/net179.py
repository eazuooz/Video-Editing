"""A square tabletop net. SI units, 60 Hz pictures and four steps per tick.

The border is clamped. The ball and movable knots advance in 3D on a
gravity-free test bench. Every shot starts from the flat jig. In repeat
mode only wear and missing links carry over. These are demonstration
parameters, unrelated to a particular game or a real material.
"""
from copy import deepcopy
from functools import lru_cache
from math import dist, sqrt

FPS,SUB,ITERS,END=60,4,5,42
H=1/(FPS*SUB)
N,L=6,.18
RADIUS,CORD=.115,.004
R=RADIUS+CORD
SPAN=(N-1)*L/2
REST=tuple(((j-(N-1)/2)*L,((N-1)/2-i)*L,0.) for i in range(N) for j in range(N))
PINS=tuple(i for i in range(N*N) if i%N in (0,N-1) or i//N in (0,N-1))
EDGES=tuple((i,i+d) for i in range(N*N) for d in (1,N)
            if i+d<N*N and (d==N or i%N<N-1))
RIM=tuple((a,b) for a,b in EDGES if a in PINS and b in PINS)
LINKS=tuple((a,b) for a,b in EDGES if a not in PINS or b not in PINS)
INV=tuple(0. if i in PINS else 50. for i in range(N*N))
BALL_INV=1/.32
SPEEDS=(3,4,5,6)
ALPHA={'fresh':.001,'repeat':.001,'stiff':.0005,'soft':.002}
CASES=tuple(ALPHA)
YIELD_N,LIMIT_NS=6.,1.
START=(.018,.01,-.43)


def _stretch(p,a,b,lam,alpha):
    m,n=p[a],p[b]
    x,y,z=n[0]-m[0],n[1]-m[1],n[2]-m[2]
    length=sqrt(x*x+y*y+z*z)
    if length<1e-10:
        return lam
    # XPBD with C=length-L <= 0. Slack cord exerts no compression.
    wa,wb=INV[a],INV[b]
    dl=min(-lam,(L-length-alpha*lam)/(wa+wb+alpha))
    u,v=wa*dl/length,wb*dl/length
    m[0]-=u*x;m[1]-=u*y;m[2]-=u*z
    n[0]+=v*x;n[1]+=v*y;n[2]+=v*z
    return lam+dl


def _contact(p,ball,a,b):
    """Frictionless positional projection onto a segment capsule.
    The closest point shares correction between the two end knots.
    """
    m,n=p[a],p[b]
    x,y,z=n[0]-m[0],n[1]-m[1],n[2]-m[2]
    dx,dy,dz=ball[0]-m[0],ball[1]-m[1],ball[2]-m[2]
    q=x*x+y*y+z*z
    t=max(0.,min(1.,(dx*x+dy*y+dz*z)/q)) if q>1e-12 else 0.
    dx-=t*x;dy-=t*y;dz-=t*z
    q=dx*dx+dy*dy+dz*dz
    if q>=R*R:
        return False
    if q<1e-16:
        raise ArithmeticError('Degenerate contact normal')
    dist=sqrt(q)
    u=1-t
    scale=(R-dist)/(dist*(BALL_INV+INV[a]*u*u+INV[b]*t*t))
    for j,d in enumerate((dx,dy,dz)):
        ball[j]+=scale*BALL_INV*d
        m[j]-=scale*INV[a]*u*d
        n[j]-=scale*INV[b]*t*d
    return True


def _state(j,p,edge,lam,ball=None):
    u,w=LINKS[edge]
    return dict(iteration=j,points=[q[:] for q in p],ball=ball[:] if ball else None,
                length=dist(p[u],p[w]),multiplier=lam[edge])


def tug(case='fresh'):
    """One isolated prediction. Move knot 14 left by 60 mm before solving.
    Track link 14-15 through the same XPBD passes, without a ball or wear.
    """
    p=[list(q) for q in REST]
    p[14][0]-=.06
    i=LINKS.index((14,15))
    lam=[0.]*len(LINKS)
    alpha=ALPHA[case]/H**2
    steps=[_state(0,p,i,lam)]
    for j in range(1,ITERS+1):
        for k,(a,b) in enumerate(LINKS):
            lam[k]=_stretch(p,a,b,lam[k],alpha)
        steps.append(_state(j,p,i,lam))
    return dict(edge=i,passes=steps)


def _shot(case,shot,prior):
    speed=SPEEDS[shot-1]
    damage=list(prior)
    p=[list(q) for q in REST]
    v=[[0.,0.,0.] for _ in p]
    ball=list(START)
    vb=[0.,0.,float(speed)]
    alpha=ALPHA[case]/H**2
    live={i:edge for i,edge in enumerate(LINKS) if damage[i]<LIMIT_NS}
    events=[]
    touch=cleared=returned=None
    peak=peak_z=0.
    peak_at=0
    points=[]
    contacts=set()
    trace={}
    largest=-1.

    def snapshot(t):
        points.append(dict(case=case,shot=shot,tick=t,speed=speed,
            points=[a[:] for a in p],ball=ball[:],velocity=vb[:],
            depth=max(q[2] for q in p),contacts=sorted(contacts),broken=[i for i in range(len(LINKS)) if i not in live],
            damageNs=damage[:],firstContactStep=touch,clearStep=cleared,returnStep=returned))
        contacts.clear()

    snapshot(0)
    for k in range(1,END*SUB+1):
        old=p;before=ball
        p=[[a[j]+H*.985*b[j] for j in range(3)] for a,b in zip(p,v)]
        ball=[x+H*s for x,s in zip(ball,vb)]
        lambdas=[0.]*len(LINKS)
        # Keep a replay of the largest predicted extension in this shot.
        # Index 0 is prediction. Frames 1..5 include contact corrections.
        length,edge=max((dist(p[a],p[b]),i) for i,(a,b) in live.items())
        capture=length>largest
        if capture:
            largest=length
            trace=dict(step=k,edge=edge,passes=[_state(0,p,edge,lambdas,ball)])
        # Keep the multiplier within this step. Reset it at the next prediction.
        for j in range(1,ITERS+1):
            for i,(a,b) in live.items():
                lambdas[i]=_stretch(p,a,b,lambdas[i],alpha)
            for i,(a,b) in live.items():
                za,zb=p[a][2]-ball[2],p[b][2]-ball[2]
                if (za>R and zb>R) or (za<-R and zb<-R):
                    continue
                if _contact(p,ball,a,b):
                    contacts.add(i)
                    if touch is None:
                        touch=k
            if capture:
                trace['passes'].append(_state(j,p,edge,lambdas,ball))
        vb=[(a-b)/H for a,b in zip(ball,before)]
        v=[[(a[j]-b[j])/H for j in range(3)] for a,b in zip(p,old)]
        for i in list(live):
            # Tension estimate from XPBD. The failure model is a separate
            # choice: integrate only the part above a 6 N allowance.
            tension=-lambdas[i]/H**2
            peak=max(peak,tension)
            damage[i]+=H*max(0.,tension-YIELD_N)
            if damage[i]>=LIMIT_NS:
                del live[i]
                events.append(dict(step=k,edge=i,vz=round(vb[2],4),wearNs=round(damage[i],6)))
        depths=[p[a][2] for edge in live.values() for a in edge]
        back,front=max(depths),min(depths)
        if back>peak_z:
            peak_z,peak_at=back,k
        # Crossing Z=0 alone does not count. The whole ball must clear
        # the remaining net inside the frame. Hanging strands still count.
        inside=max(abs(ball[0]),abs(ball[1]))+R<SPAN
        if cleared is None and inside and ball[2]-R>back and vb[2]>0:
            cleared=k
        if returned is None and touch is not None and ball[2]+R<front and vb[2]<0:
            returned=k
        if k%SUB==0:
            snapshot(k//SUB)

    detail=dict(speed=speed,startBroken=points[0]['broken'],breaks=events,
                endBroken=points[-1]['broken'],firstContactStep=touch,
                clearStep=cleared,returnStep=returned,
                peakDepthMm=round(peak_z*1000,2),peakDepthStep=peak_at,
                displayPeakMm=round(max(r['depth'] for r in points)*1000,2),
                peakTensionN=round(peak,3),maxWearNs=round(max(damage),5),
                finalVz=round(vb[2],4),probeStep=trace['step'],probeEdge=trace['edge'],
                lengthsMm=[round(q['length']*1000,3) for q in trace['passes']])
    return points,trace,detail


@lru_cache(maxsize=10)
def _run(case,shot):
    if case not in CASES or type(shot)!=int or shot not in range(1,len(SPEEDS)+1):
        raise ValueError('Unknown trial or shot')
    if case in ('stiff','soft') and shot!=2:
        raise ValueError('Compliance controls use the 4 m/s shot')
    if case=='repeat' and shot>1:
        prior=_run(case,shot-1)[0][-1]['damageNs']
    else:
        prior=[0.]*len(LINKS)
    return _shot(case,shot,prior)


def frame(case,tick,shot=2):
    """Integer presentation ticks. contacts covers the last four substeps."""
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Bad 60 Hz tick')
    return deepcopy(_run(case,shot)[0][tick])


def probe(case='fresh',shot=2):
    """Predicted and corrected geometry for one physical substep."""
    return deepcopy(_run(case,shot)[1])


def report():
    trials={}
    for case in CASES:
        numbers=range(1,len(SPEEDS)+1) if case in ('fresh','repeat') else (2,)
        trials[case]=[deepcopy(_run(case,j)[2]) for j in numbers]
    return dict(fps=FPS,lastTick=END,stepsPerTick=SUB,iterations=ITERS,
        points=N*N,fixed=len(PINS),rimSegments=len(RIM),links=len(LINKS),spacingMm=round(L*1000),
        tugLengthsMm={c:[round(p['length']*1000,3) for p in tug(c)['passes']]
                      for c in ('stiff','fresh','soft')},
        ballRadiusMm=round(RADIUS*1000),cordRadiusMm=round(CORD*1000),
        complianceMPerN=dict(ALPHA),allowanceN=YIELD_N,breakDoseNs=LIMIT_NS,
        speeds=list(SPEEDS),trials=trials,
        firstPass={c:next((i for i,q in enumerate(trials[c],1) if q['clearStep'] is not None),None)
                   for c in ('fresh','repeat')},
        scope='Flat reset before each shot. Repeat keeps wear and cuts. Discrete contact with '
              'interior links only. Speeds, damping and wear are demonstration choices.')
