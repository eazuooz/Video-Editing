"""A free-standing toy festival arch. Metres, +Y up, viewer on -Z, 60 Hz.

Voronoi cells are cut in the decorative front plane and extruded together.
Link grades and pulses are fictional game switches, never structural loads.
No fracture mechanics, game footage or actual destruction API is used.
"""
from math import cos,dist,pi,sin,tan

HZ,END,FIRST,SECOND=60,150,30,90
INNER,OUTER,SPRING,DEPTH=1.,1.8,2.,.18
GRAVITY,RANGE=9.81,.56
MID=(INNER+OUTER)/2
ANGLES=tuple(j*pi/5 for j in range(6))
GRADES=(1,1,2,2,1,1,2,2,1,1)
FEET=(0,10)
MOTIF=((-0.19,-.13),(.18,-.14),(.15,.14),(-.16,.12),(0.,0.))
EPS=1e-9


def _arc(r,a):
    return (r*cos(a),SPRING+r*sin(a))


def _clean(polygon):
    points=[]
    for p in polygon:
        if not points or dist(p,points[-1])>EPS:
            points.append(p)
    if len(points)>1 and dist(points[0],points[-1])<EPS:
        points.pop()
    return tuple(points)


def _clip(poly,nx,ny,limit):
    """Keep the closed half-plane nx*x+ny*y<=limit of a convex polygon."""
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        a=nx*p[0]+ny*p[1]-limit
        b=nx*q[0]+ny*q[1]-limit
        if a<=EPS:
            out.append(p)
        if (a>EPS)!=(b>EPS):
            s=a/(a-b)
            out.append((p[0]+s*(q[0]-p[0]),p[1]+s*(q[1]-p[1])))
    return _clean(out)


def nearest(poly,sites,index):
    """Intersect perpendicular bisectors. Ties share a boundary of zero area."""
    if type(index)!=int or not 0<=index<len(sites) or len(set(map(tuple,sites)))!=len(sites):
        raise ValueError('Expected distinct sites and a valid index')
    x,y=sites[index]
    poly=tuple(map(tuple,poly))
    for j,(u,v) in enumerate(sites):
        if j!=index:
            poly=_clip(poly,u-x,v-y,(u*u+v*v-x*x-y*y)/2)
    return poly


def area(poly):
    return .5*sum(a*d-b*c for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]))


# The legs and crown meet on y=2. Each side and each crown sector has
# one straight inner edge, so it can be trimmed with one final plane.
LEGS=tuple((-MID,y) for y in (.25,.90,SPRING-MID*tan(pi/10)))
SITES=LEGS+tuple(_arc(MID/cos(pi/10),pi-(j+.5)*pi/5) for j in range(5))+tuple(
    (-x,y) for x,y in reversed(LEGS))
HULL=((-OUTER,0.),(OUTER,0.))+tuple(_arc(OUTER,a) for a in ANGLES)
# Follow the inner opening first, then the outer boundary. This boundary has a doorway, not a solid base.
OUTLINE=((-OUTER,0.),(-INNER,0.))+tuple(_arc(INNER,a) for a in reversed(ANGLES))+(
    (INNER,0.),(OUTER,0.))+tuple(_arc(OUTER,a) for a in ANGLES)


def _piece(i):
    raw=nearest(HULL,SITES,i)
    if i<3 or i>7:
        return _clip(raw,1 if i<3 else -1,0,-INNER)
    a=pi-(i-3+.5)*pi/5
    return _clip(raw,-cos(a),-sin(a),-INNER*cos(pi/10)-SPRING*sin(a))


CELLS=tuple(_piece(i) for i in range(len(SITES)))


def _common(a,b):
    shared=[p for p in a if any(dist(p,q)<EPS for q in b)]
    return tuple(shared) if len(shared)==2 and dist(*shared)>EPS else ()


LINKS=tuple((i,j,_common(a,b)) for i,a in enumerate(CELLS)
            for j,b in enumerate(CELLS) if i<j and _common(a,b))
MIDPOINTS=tuple(((x+u)/2,(y+v)/2) for _,_,((x,y),(u,v)) in LINKS)


def geometry():
    return dict(outline=[list(p) for p in OUTLINE],depth=DEPTH,sites=[list(p) for p in SITES],
                cells=[[list(p) for p in poly] for poly in CELLS],
                links=[dict(ids=[i,j],ends=[list(p) for p in edge],grade=GRADES[k])
                       for k,(i,j,edge) in enumerate(LINKS)])


def detail(index):
    """Translate a five-site stamp and re-cut just one of the matching side panels."""
    if type(index)!=int or index not in (1,9):
        raise ValueError('Choose side panel 1 or 9')
    x,y=SITES[index]
    sites=[(x+u,y+v) for u,v in MOTIF]
    cells=[nearest(CELLS[index],sites,i) for i in range(len(sites))]
    return dict(host=index,sites=[list(p) for p in sites],
                pieces=[[list(p) for p in cell] for cell in cells],
                bisectors=len(sites)*(len(sites)-1))


def components(cut):
    """Find intact links to either base. Detached connected cells remain one group."""
    cut=set(cut)
    if any(type(i)!=int or not 0<=i<len(LINKS) for i in cut):
        raise ValueError('Unknown bond')
    edges=[set() for _ in CELLS]
    for k,(i,j,_) in enumerate(LINKS):
        if k not in cut:
            edges[i].add(j)
            edges[j].add(i)
    unseen=set(range(len(CELLS)))
    fixed,free=[],[]
    while unseen:
        group=set()
        pending=[min(unseen)]
        while pending:
            i=pending.pop()
            if i in unseen:
                unseen.remove(i)
                group.add(i)
                pending.extend(edges[i])
        if group.intersection(FEET):
            fixed.extend(group)
        else:
            free.append(sorted(group))
    return sorted(fixed),free


# Each cue names a virtual touch point and a discrete game grade.
CASES={
    'mark':((FIRST,5,0),),
    'preset_left':((FIRST,1,1),),'preset_right':((FIRST,9,1),),
    'crown':((FIRST,5,1),),'weak':((FIRST,3,1),),'strong':((FIRST,3,2),),
    'left':((FIRST,1,1),),'right':((FIRST,9,1),),
    'support':((FIRST,1,1),(SECOND,9,1)),
}


def _shift(group,ticks,preset):
    # Slide the cut-out clear of the display in 10 ticks, then drop to y=0.
    # The detached span uses a second display lane. No collision solver.
    height=min(p[1] for i in group for p in CELLS[i])
    elapsed=max(0,ticks-10)/HZ
    u=min(1.,ticks/10)
    z=(-.64 if len(group)>1 else -.30)*u*u*(3-2*u)
    if preset:
        k=min(1.,elapsed/.75)
        fall=height*k*k*(3-2*k)
    else:
        fall=min(height,GRAVITY*elapsed**2/2)
    return [0.,-fall,z]


def frame(case,tick):
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected an arch cue and a tick from 0 to 150')
    preset=case.startswith('preset_')
    cut=set()
    started={}
    events=[]
    decals=[]
    for time,site,grade in CASES[case]:
        if tick>=time-12:
            decals.append(dict(site=site,start=time-12,radius=.06+.12*min(1,(tick-time+12)/12)))
        if tick<time:
            continue
        near=[k for k,p in enumerate(MIDPOINTS) if dist(SITES[site],p)<=RANGE]
        loose=[4,5] if preset else [k for k in near if GRADES[k]<=grade]
        new=sorted(set(loose)-cut)
        cut.update(new)
        _,free=components(cut)
        for group in free:
            started.setdefault(tuple(group),time)
        events.append(dict(tick=time,site=site,grade=grade,near=near,cut=new))
    fixed,free=components(cut)
    groups=[]
    for ids in free:
        t=started[tuple(ids)]
        groups.append(dict(ids=ids,since=t,shift=_shift(ids,tick-t,preset)))
    return dict(case=case,tick=tick,skin='pieces' if cut else 'whole',preset=preset,
                events=events,decals=decals,cut=sorted(cut),fixed=fixed,groups=groups,
                dust=[5 if preset else e['site'] for e in events if e['cut'] and tick-e['tick']<12])


def report():
    def state(case,t):
        f=frame(case,t)
        return dict(skin=f['skin'],cut=f['cut'],held=len(f['fixed']),groups=[g['ids'] for g in f['groups']])
    return dict(hz=HZ,end=END,unit='m',depth=DEPTH,sites=len(SITES),links=len(LINKS),
                area=round(area(OUTLINE),6),piecesArea=round(sum(map(area,CELLS)),6),
                anchors=list(FEET),marksFrom=FIRST-12,first=FIRST,second=SECOND,radius=RANGE,
                outcomes={k:state(k,END) for k in CASES},oneSide=state('support',FIRST),
                detail=dict(hosts=[1,9],pieces=5,bisectors=detail(1)['bisectors'],
                            untouched=len(CELLS)-1,translation=2*MID),
                scope='Scripted toy. A local update tests one panel. No timing or real fracture claims.')
