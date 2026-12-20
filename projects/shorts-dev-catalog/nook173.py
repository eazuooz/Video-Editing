"""Toy room, metres and seconds. Deterministic cosine-weighted ambient visibility.

A fixed floor point faces +Y. Compare finite segments against solid boxes, then
discard hits outside an overhead orthographic XZ rectangle. The latter isolates
missing field of view only: it still knows geometry inside the rectangle. It is
not a depth-buffer algorithm, a game implementation, or a performance model.
"""
from math import cos, hypot, isfinite, sqrt, sin, tau

HZ, END = 60, 60
RADIUS = .50
GAP = .02
LIFT = .20
ORIGIN = (0.,0.,0.)
WINDOW = (-.50,.50,-.50,.50)  # left, right, back, front
CASES = ('clear','contact','raised','lift','wall','corner','crop','pan')


def directions(rings=4, sectors=8):
    """Equal area on the unit disk induces cosine / pi on the upper hemisphere."""
    if any(type(n)!=int or n<1 for n in (rings,sectors)):
        raise ValueError('Expected positive integer ring and sector counts')
    result=[]
    for i in range(rings):
        u=(i+.5)/rings
        for j in range(sectors):
            a=tau*(j+.5)/sectors
            result.append((sqrt(u)*cos(a),sqrt(1-u),sqrt(u)*sin(a)))
    return tuple(result)


RAYS=directions()


def _number(v):
    return type(v) in (int,float) and isfinite(v)


def _box(name,lo,hi):
    if not all(_number(a) and _number(b) and a<b for a,b in zip(lo,hi,strict=True)):
        raise ValueError('Invalid box')
    return dict(name=name,lo=list(lo),hi=list(hi))


def room(case,tick):
    """A plinth-style chest, or one or two perpendicular wall panels."""
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a room test and integer tick 0..60')
    t=tick/END
    t=t*t*(3-2*t)
    height=LIFT if case=='raised' else LIFT*t if case=='lift' else 0.
    shift=.49*(1 if case=='crop' else t if case=='pan' else 0)
    boxes=[]
    if case in ('wall','corner'):
        boxes.append(_box('right',(GAP,0,-.50),(GAP+.04,.50,.50)))
        if case=='corner':
            boxes.append(_box('back',(-.50,0,GAP),(GAP,.50,GAP+.04)))
    elif case!='clear':
        boxes.append(_box('chest',(GAP,height,-.20),(GAP+.40,height+.20,.20)))
    return boxes,[WINDOW[0]-shift,WINDOW[1]-shift,*WINDOW[2:]]


def _entry(origin,unit,box):
    """Nearest AABB slab entry in metres. Reject intervals entirely behind the floor point."""
    start,stop=0.,float('inf')
    for p,v,a,b in zip(origin,unit,box['lo'],box['hi'],strict=True):
        if abs(v)<1e-14:
            if p<a or p>b:
                return None
            continue
        x,y=(a-p)/v,(b-p)/v
        start=max(start,min(x,y))
        stop=min(stop,max(x,y))
        if start>stop or stop<=0:
            return None
    return start


def cast(boxes,direction,origin=ORIGIN,radius=RADIUS):
    """Normalize the direction. Positive hits at the radius are included."""
    if (len(origin)!=3 or len(direction)!=3 or
        not all(_number(x) for v in (origin,direction) for x in v) or
        origin[1]!=0 or direction[1]<=0 or not _number(radius) or radius<=0):
        raise ValueError('Need a finite floor point, upward ray and positive reach')
    length=hypot(*direction)
    if not isfinite(length):
        raise ValueError('Direction magnitude out of bounds')
    unit=[v/length for v in direction]
    stop=radius
    hit=None
    for box in boxes:
        d=_entry(origin,unit,box)
        if d is not None and (d<stop or d==stop and hit is None):
            hit,stop=box['name'],d
    return dict(unit=unit,hit=hit,metres=stop,end=[p+stop*v for p,v in zip(origin,unit)])


def _inside(point,rect):
    x,_,z=point
    return rect[0]<=x<rect[1] and rect[2]<=z<rect[3]


def _count(n,total):
    return dict(blocked=n,open=total-n,visibility=(total-n)/total)


def frame(case,tick):
    """JSON-ready geometric input, simultaneous full/cropped observations, and segment ends.

    'retained' means the nearest blocking point lies within the camera footprint.
    An unknown direction is counted open by the cropped estimator. A miss ends at
    0.50 m. The vertical segment is a separate control, excluded from both counts.
    """
    boxes,rect=room(case,tick)
    assert _inside(ORIGIN,rect)
    rays=[]
    for unit in RAYS:
        r=cast(boxes,unit)
        r['retained']=r['hit'] is not None and _inside(r['end'],rect)
        rays.append(r)
    return dict(case=case,tick=tick,origin=list(ORIGIN),radius=RADIUS,boxes=boxes,
                viewport=rect,rays=rays,
                full=_count(sum(r['hit'] is not None for r in rays),len(rays)),
                cropped=_count(sum(r['retained'] for r in rays),len(rays)),
                overhead=cast(boxes,(0,1,0)))


def report():
    """Fractions are for an illustrative unit ambient field, not display shades."""
    results={}
    for case in ('clear','contact','raised','wall','corner','crop'):
        f=frame(case,END)
        results[case]=dict(full=f['full'],cropped=f['cropped'],
                           overheadClear=f['overhead']['hit'] is None)
    chest,_=room('contact',0)
    probe=[]
    for distance in (.02,.05,.10,.20,.50):
        at=(GAP-distance,0.,0.)
        hits=sum(cast(chest,r,origin=at)['hit'] is not None for r in RAYS)
        probe.append(dict(gap=distance,blocked=hits))
    # More strata are a sampling check, not a ground-truth lighting solution.
    fine=directions(16,64)
    dense={}
    for case in ('contact','raised','corner'):
        boxes,_=room(case,END)
        dense[case]=sum(cast(boxes,r)['hit'] is not None for r in fine)
    return dict(hz=HZ,end=END,unit='m',radius=RADIUS,gap=GAP,lift=LIFT,
                directions=len(RAYS),results=results,probe=probe,
                moreSamples=dict(directions=len(fine),blocked=dense),
                scope='Finite cosine-weighted visibility. The crop discards offscreen hits only.')
