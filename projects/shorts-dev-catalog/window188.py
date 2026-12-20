"""One pane in an original model night train. All coordinates in local cm.

The pane is at z=0, +x right, +y up, +z into the cabin. A point on the
pane defines a ray, not a screen pixel. No real train or game data here.
"""
from math import isfinite

FPS,END=60,540
PANE=(100,60)                    # half extents
ROOM=(120,90,240)                 # half width, half height, full depth
CENTER=(0,0,-240)
LIGHT=(0,0,240)
CASES=('flat','walls','paint','solid')
# Local template index per window. A whole train reuses three chair layouts.
LAYOUT=(0,1,2,0,1,2)
SHIFT=(0,44,-44)
PITCH=280
CHAIR=(('backrest',(-24,-52,80),(24,20,96)),
       ('seat',(-24,-54,40),(24,-40,80)),
       ('base',(-16,-90,50),(16,-54,88)))
EPS=1e-9


def _template(k):
    if type(k)!=int or not 0<=k<len(SHIFT):
        raise ValueError('Unknown carriage layout')
    return SHIFT[k]


def eye(tick):
    """60 Hz traverse right, left, center, then above and below the pane."""
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Unknown time')
    if tick<=360:
        x=2*tick if tick<=90 else 360-2*tick if tick<=270 else 2*tick-720
        return [x,0,-240]
    return [0,2*(tick-360) if tick<=420 else 960-2*tick,-240]


def project(camera,point):
    """Intersection of the eye-to-feature line with the pane plane, unclipped."""
    if not (camera[2]<0<=point[2]) or not all(map(isfinite,(*camera,*point))):
        raise ValueError('Expected an exterior eye and an interior point')
    return [(c*point[2]-p*camera[2])/(point[2]-camera[2])
            for c,p in zip(camera[:2],point[:2])]


def _shell(x,y,a,b):
    # March in z, not Euclidean distance. There is no front face.
    w,h,d=ROOM
    z,face=d,'back'
    for p,s,m,lo,hi in ((x,a,w,'left','right'),(y,b,h,'floor','ceiling')):
        if s:
            t=((m if s>0 else -m)-p)/s
            if t<z:
                z,face=t,hi if s>0 else lo
    return z,face


def _chair(x,y,a,b,limit,shift):
    """Nearest slab entry. Tangencies count. Parallel rays avoid division by zero."""
    hit=None
    for name,lo,hi in CHAIR:
        near,far,side=lo[2],min(hi[2],limit),'front'
        for p,s,L,H,l,r in ((x-shift,a,lo[0],hi[0],'left','right'),
                            (y,b,lo[1],hi[1],'bottom','top')):
            if not s:
                if not L<=p<=H:
                    far=-1
                continue
            t0,t1=(L-p)/s,(H-p)/s
            if min(t0,t1)>near:
                near,side=min(t0,t1),l if s>0 else r
            far=min(far,max(t0,t1))
        if near<=far+EPS and (hit is None or near<hit[0]):
            hit=(near,name,side)
    return hit


def sample(case,camera,pane=(0,0),template=0):
    """One pane sample. Flat uses the fixed frontal image; walls omit the chair;
    paint bakes the frontal silhouette on the shell; solid intersects the chair.
    The flat image lives at z=0. wallZCm describes the shell under any chair.
    """
    x,y=pane
    shift=_template(template)
    if (case not in CASES or len(camera)!=3 or camera[2]>=0 or
            not all(map(isfinite,(*camera,x,y)))):
        raise ValueError('Unknown mode or invalid eye or pane coordinates')
    if abs(x)>PANE[0] or abs(y)>PANE[1]:
        return None
    cx,cy,cz=CENTER if case=='flat' else camera
    a,b=(x-cx)/-cz,(y-cy)/-cz
    depth,wall=_shell(x,y,a,b)
    X,Y=x+a*depth,y+b*depth
    surface='lamp' if wall=='back' and abs(X)<=20 and abs(Y)<=14 else wall
    z,face=depth,wall
    if case in ('flat','solid'):
        hit=_chair(x,y,a,b,depth,shift)
        if hit:
            z,surface,face=hit
    elif case=='paint':
        # A fixed pattern on the walls and floor. Never intersect furniture along
        # the moving eye ray. Only use the central view to define that pattern.
        u,v=project(CENTER,(X,Y,depth))
        hit=_chair(u,v,u/-CENTER[2],v/-CENTER[2],depth,shift)
        if hit:
            surface='painted-'+hit[1]
    if case=='flat':
        z,face=0,'pane'
    return dict(wall=wall,wallZCm=depth,surface=surface,face=face,
                xyzCm=[x+a*z,y+b*z,z])


def frame(case,tick,template=0):
    """Feature positions are projections *before* visibility testing."""
    c=eye(tick)
    dx=_template(template)
    lamp=project(c,LIGHT)
    chair=project(c,(dx,0,80))
    if case=='flat':
        lamp,chair=project(CENTER,LIGHT),project(CENTER,(dx,0,80))
    elif case=='paint':
        # The same frontal point sits on the back wall at 1.5 times its X.
        chair=project(c,(1.5*dx,0,ROOM[2]))
    elif case=='walls':
        chair=None
    target=sample(case,c,lamp,template)
    return dict(case=case,tick=tick,template=template,eyeCm=c,
                center=sample(case,c,(0,0),template),lampCm=lamp,
                chairCm=chair,lampRay=target,lampCenterVisible=target is not None
                and target['surface']=='lamp')


def window(camera,index,pane=(0,0)):
    """One train-space eye, one local pane sample. Only the origin changes."""
    if type(index)!=int or not 0<=index<len(LAYOUT):
        raise ValueError('Unknown pane')
    c=[camera[0]-PITCH*index,camera[1],camera[2]]
    return sample('solid',c,pane,LAYOUT[index])


def report():
    def center(tick):
        f=frame('walls',tick)
        return dict(tick=tick,eyeCm=f['eyeCm'],hit=f['center']['xyzCm'],
                    face=f['center']['face'])
    def compare(case,tick):
        f=frame(case,tick)
        return dict(tick=tick,chair=f['chairCm'],lamp=f['lampCm'],
                    lampCenterVisible=f['lampCenterVisible'])
    first=next(t for t in range(91) if frame('solid',t)['lampCenterVisible'])
    return dict(fps=FPS,lastTick=END,paneCm=[2*p for p in PANE],
                cabinCm=[2*ROOM[0],2*ROOM[1],ROOM[2]],layout=list(LAYOUT),
                windows=len(LAYOUT),templates=len(set(LAYOUT)),
                shell=[center(t) for t in (0,45,60,90,270,420,540)],
                comparison={case:[compare(case,t) for t in (0,60,90)] for case in CASES},
                firstLampCenterTick=first,eyeAtRevealCm=eye(first),
                rightEdge=sample('solid',eye(60),(49,0)),
                scope='Analytic pane samples on a model train. Lamp visibility concerns '
                      'its center only. No renderer cost or commercial implementation inferred.')
