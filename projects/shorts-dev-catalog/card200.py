"""A pop-up postcard and a rolling marble. 60 Hz, centimetres, +Y up.

The postcard is a bounded volume in its own coordinates. Half-spaces
a*x+b*y+c*z <= d give closed convex pieces, including the new cut faces.
Only a translation separates the two tables. No camera images or game data.
"""
from functools import lru_cache
from itertools import combinations
from math import atan2, degrees, sqrt

FPS,END=60,250
CUT,PASTE,ROLL=30,60,90
SHIFT=500
NEAR,FAR=100,300
RADIUS,SPEED,GRAVITY=10,120,1000
CASES=('perspective','source','flat','sky','skip','late','bridge')
WINDOW=((0,0,-1,-NEAR),(0,0,1,FAR),(-2,0,-1,0),(2,0,-1,0),
        (0,-10,-3,0),(0,10,-3,0))


def box(x0,x1,y0,y1,z0,z1):
    if not (x0<x1 and y0<y1 and z0<z1):
        raise ValueError('Empty box')
    return ((-1,0,0,-x0),(1,0,0,x1),(0,-1,0,-y0),
            (0,1,0,y1),(0,0,-1,-z0),(0,0,1,z1))


STONE=box(-160,160,-20,-10,60,350)
BARS=tuple(box(x-5,x+5,-90,90,195,205) for x in (-120,-60,0,60,120))
BANKS=(box(-90,90,-40,-10,0,NEAR),box(-90,90,-40,-10,FAR,400))
TRAY=box(-45,45,-145,-135,100,190)


def _dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def _cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def _sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


@lru_cache(None)
def vertices(solid):
    """Intersect triples. Classify in integer numerators before division."""
    result=set()
    for a,b,c in combinations(solid,3):
        u,v,w=_cross(b,c),_cross(c,a),_cross(a,b)
        d=_dot(a,u)
        if not d:
            continue
        p=tuple(a[3]*u[i]+b[3]*v[i]+c[3]*w[i] for i in range(3))
        if d<0:
            d,p=-d,tuple(-t for t in p)
        if all(_dot(n,p)<=n[3]*d for n in solid):
            result.add(tuple(t/d for t in p))
    return tuple(sorted(result))


def split(solid,plane):
    """Return inside and outside, discarding zero-volume contacts."""
    values=[_dot(plane,p)-plane[3] for p in vertices(solid)]
    if max(values)<=1e-8:
        return solid,None
    if min(values)>=-1e-8:
        return None,solid
    return solid+(plane,),solid+(tuple(-t for t in plane),)


@lru_cache(None)
def carve(solid,planes=WINDOW):
    """Keep disjoint outside fragments; only the inside continues to the next cut."""
    inside=solid
    outside=[]
    for plane in planes:
        inside,fragment=split(inside,plane)
        if fragment:
            outside.append(fragment)
        if not inside:
            break
    return inside,tuple(outside)


def _center(points):
    return tuple(sum(row)/len(points) for row in zip(*points))


@lru_cache(None)
def faces(solid):
    """Outward-wound loops, also closing the surfaces made by clipping."""
    pts=vertices(solid)
    parts=[]
    for n in solid:
        ids=[j for j,p in enumerate(pts) if abs(_dot(n,p)-n[3])<1e-8]
        if len(ids)<3:
            continue
        center=_center([pts[j] for j in ids])
        u=_sub(pts[ids[0]],center)
        v=tuple(t/sqrt(_dot(n,n)) for t in _cross(n,u))
        def angle(j):
            p=_sub(pts[j],center)
            return atan2(_dot(v,p),_dot(u,p))
        parts.append(tuple(sorted(ids,key=angle)))
    return tuple(parts)


def volume(solid):
    pts=vertices(solid)
    origin=_center(pts)
    v=[_sub(p,origin) for p in pts]
    return sum(_dot(v[f[0]],_cross(v[a],v[b])) for f in faces(solid)
               for a,b in zip(f[1:],f[2:]))/6


def span(solid,x,y):
    """Intersection of a line parallel to +Z with one piece. None means empty."""
    lo,hi=-float('inf'),float('inf')
    for a,b,c,d in solid:
        rem=d-a*x-b*y
        if c>0:
            hi=min(hi,rem/c)
        elif c<0:
            lo=max(lo,rem/c)
        elif rem<0:
            return None
    return (lo,hi) if lo<=hi else None


def _erase(parts):
    return tuple(q for part in parts for q in carve(part)[1])


CARD=carve(STONE)[0]
OPEN=_erase(BARS)


def _phase(case,t):
    if case=='perspective':
        return 'compare'
    if case=='source':
        return 'cut'+str(min(6,t//15))
    if case=='flat' or t<CUT:
        return 'unchanged'
    if case=='skip':
        return 'overlap' if t>=PASTE else 'unchanged'
    if case=='late':
        return 'overlap' if t<PASTE else 'erasedLast'
    return 'joined' if t>=PASTE and case=='bridge' else 'cleared'


@lru_cache(None)
def pieces(phase):
    """Source-table or destination-table solids, before the display offset."""
    if phase=='compare':
        return ()
    if phase in {f'cut{i}' for i in range(7)}:
        return (('stone',carve(STONE,WINDOW[:int(phase[-1])])[0]),)
    if phase not in ('unchanged','overlap','cleared','joined','erasedLast'):
        raise ValueError('Unknown table phase')
    bars=BARS if phase in ('unchanged','overlap') else OPEN
    decks=(CARD,) if phase in ('overlap','joined') else _erase((CARD,)) if phase=='erasedLast' else ()
    return (('near',BANKS[0]),('far',BANKS[1]),('tray',TRAY))+tuple(
        ('bar',p) for p in bars)+tuple(('bridge',p) for p in decks)


def geometry(phase):
    """Fresh indexed meshes. Their X offsets locate them on the two tables."""
    offset=0 if phase.startswith('cut') else SHIFT
    return [dict(kind=name,xyzCm=[[x+offset,y,z] for x,y,z in vertices(s)],
                 faces=[list(f) for f in faces(s)]) for name,s in pieces(phase)]


@lru_cache(None)
def _track(phase):
    # Center-lane checks for the broad flat decks and straight central bar.
    pieces_here=pieces(phase)
    runs=[span(s,0,-RADIUS) for k,s in pieces_here if k in ('near','far','bridge')]
    support=0
    for a,b in sorted(p for p in runs if p):
        if a>support:
            break
        support=max(support,b)
    stops=[span(s,0,0) for k,s in pieces_here if k=='bar']
    wall=min((p[0] for p in stops if p),default=None)
    return support,wall


def _ball(phase,t):
    edge,wall=_track(phase)
    elapsed=max(0,t-ROLL)/FPS
    z=min(350,30+SPEED*elapsed)
    mode='ready' if t<ROLL else 'rolling'
    y=0
    if wall is not None and wall-RADIUS<=min(edge,z):
        z,mode=wall-RADIUS,'blocked'
    elif z>edge:
        tray_top=max(p[1] for p in vertices(TRAY))
        drop_time=sqrt(2*(-tray_top-RADIUS)/GRAVITY)
        dt=(z-edge)/SPEED
        mode='caught' if dt>=drop_time else 'falling'
        dt=min(dt,drop_time)
        y=-GRAVITY*dt*dt/2
        z=edge+SPEED*dt
    elif z==350:
        mode='across'
    return dict(xyzCm=[SHIFT,y,z],rotationDeg=degrees((z-30)/RADIUS),status=mode)


def frame(case,tick):
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Unknown run or tick')
    phase=_phase(case,tick)
    out=dict(case=case,tick=tick,phase=phase)
    if case=='perspective':
        # Project onto a sensor 100 cm ahead, measured relative to the moving eye.
        eye=min(tick,60)/2
        centers=[-eye*100/z for z in (100,300)]
        return dict(out,eyeX=eye,widthsCm=[40,120],depthsCm=[100,300],
                    projectedWidthsCm=[w*100/z for w,z in ((40,100),(120,300))],
                    projectedCentersCm=centers,separationCm=abs(centers[1]-centers[0]))
    if case=='source':
        stone=pieces(phase)[0][1]
        return dict(out,planeCount=int(phase[-1]),volumeCm3=volume(stone),
                    sampleDepthsCm=list(span(stone,0,-15)))
    support,bar=_track(phase)
    return dict(out,barPieces=sum(k=='bar' for k,s in pieces(phase)),
                openCenter=bar is None,deckEndCm=support,ball=_ball(phase,tick))


def report():
    def outcome(case):
        f=frame(case,END)
        return dict(centerOpen=f['openCenter'],supportTo=f['deckEndCm'],
                    status=f['ball']['status'],endYZ=f['ball']['xyzCm'][1:])
    def width(z):
        xs=[x for x,y,d in vertices(CARD) if d==z]
        return max(xs)-min(xs)
    return dict(fps=FPS,lastTick=END,cut=CUT,paste=PASTE,launch=ROLL,translationCm=SHIFT,
                perspective=[frame('perspective',t) for t in (0,60)],
                stone=dict(sourceCm3=volume(STONE),cardCm3=volume(CARD),
                           depthsCm=[NEAR,FAR],widthsCm=[width(z) for z in (NEAR,FAR)],
                           discardedParts=len(carve(STONE)[1]),gapCm=FAR-NEAR),
                bars=dict(before=len(BARS),after=len(OPEN),
                          cutBars=sum(bool(carve(b)[0]) for b in BARS),
                          removedCm3=sum(map(volume,BARS))-sum(map(volume,OPEN))),
                ball=dict(radiusCm=RADIUS,speedCmSec=SPEED,gravityCmSec2=GRAVITY),
                outcomes={case:outcome(case) for case in CASES[2:]},
                scope='Independent toy. Exact convex half-space cuts, central path only. '
                'The painted card has no collision. No commercial game behavior inferred.')
