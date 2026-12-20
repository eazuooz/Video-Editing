"""Compare Unity's native linear-light and coverage readbacks against independent projections."""
from functools import lru_cache
from math import cos, sin, radians, isfinite, hypot
import score117 as score


def compare(key,actual,want):
    if isinstance(want,list):
        if not isinstance(actual,list) or len(actual)!=len(want):
            raise ValueError((key,'Wrong sample count'))
        for a,b in zip(actual,want):
            compare(key,a,b)
    elif isinstance(want,float):
        if not isfinite(actual) or abs(actual-want)>.0015:
            raise ValueError((key,actual,want))
    elif actual!=want:
        raise ValueError((key,actual,want))


@lru_cache(None)
def dot(sweep,n):
    # Intersect the y=270.5 scanline with the exact circle, independently
    # of the 64-sided polygon and projection used by the Unity camera.
    arcs = [radians(sweep*((j+.5)/n-.5)) for j in range(n)]
    centers = [(1280*sin(a),1280*(1-cos(a))) for a in arcs]
    return tuple(sum((x+.5-u)**2+(.5-v)**2<=32**2 for u,v in centers)/n for x in range(-160,160))


@lru_cache(None)
def moving_cut(travel,n,kind):
    positions = [travel*((j+.5)/n-.5) for j in range(n)]
    if kind=='post':
        return tuple(sum(-8<=x+.5-u<8 for u in positions)/n for x in range(-42,42))
    y = .5 if kind=='star' else -23.5
    points = [((15 if j%2 else 35)*sin(radians(36*j)),
               -(15 if j%2 else 35)*cos(radians(36*j))) for j in range(10)]
    crossings = sorted(x+(y-v)*(a-x)/(b-v) for (x,v),(a,b) in zip(points,points[1:]+points[:1])
                       if (v<=y<b or b<=y<v))
    def inside(x):
        return sum(x>k for k in crossings)%2
    return tuple(sum(inside(x+.5-u) for u in positions)/n for x in range(-58,58))


def sensor(data,expected):
    if len(data)!=len(expected) or not all(isfinite(x) and -.001<=x<=1.001 for x in data):
        raise ValueError('Invalid sensor row')
    error = [abs(x-y) for x,y in zip(data,expected)]
    return dict(peak=round(max(error),6),mean=round(sum(error)/len(data),6),
                integrated=round(sum(data),4),support=sum(x>.01 for x in data))


def edge(luma):
    if len(luma)<2 or not all(isfinite(v) and -.001<=v<=1.001 for v in luma):
        raise ValueError('Bad linear luma')
    return round(max(abs(x-y) for x,y in zip(luma,luma[1:])),5)


def assess(row,frame,logs):
    """A passing trace does not substitute for viewing the full-speed shot."""
    lanes = score.validate(row)
    if len(lanes)!=len(logs):
        raise ValueError(('Wrong lane count',frame))
    metrics,flags = [],[]
    for j,(ref,t) in enumerate(zip(lanes,logs)):
        for key,value in dict(ref,frame=frame,lane=j,view=row['view'],id=row['id'],tick=row['tick']).items():
            compare(key,t[key],value)
        n = ref['count']
        if row['road']:
            tests = {'spotAlpha':moving_cut(ref['filterTravel'],n,'star'),
                     'tipAlpha':moving_cut(ref['filterTravel'],n,'tip'),
                     'postAlpha':moving_cut(ref['postTravel'],n,'post')}
        else:
            tests = {'spotAlpha':dot(ref['sweep'],n)}
        stats = {}
        for k,expected in tests.items():
            reading = stats[k] = sensor(t[k],expected)
            if reading['peak']>.09 or reading['mean']>.005:
                flags.append([frame,j,k,reading])
        for signal in ('spot','post') if row['road'] else ('spot',):
            luma = t[signal+'Luma']
            alpha = t[signal+'Alpha']
            if len(luma)!=len(alpha):
                raise ValueError('Mismatched luma and mask rows')
            contrast = stats[signal+'Edge'] = edge(luma)
            if row['road']:
                width = abs(ref['postTravel'] if signal=='post' else ref['filterTravel'])
                if (width==0 and contrast<.32) or (width>0 and contrast>.21):
                    flags.append([frame,j,'Unexpected contrast',signal,contrast])
            elif any(y<.65*a-.01 or y>.18+.64*a for y,a in zip(luma,alpha)):
                flags.append([frame,j,'Wrong linear yellow contribution'])
        if not row['road']:
            mass,x,y = t['topMass']
            u,v = ref['tipXY']
            # A centred arc's centroid falls slightly inside the true radius.
            if not 44<=mass<=57 or not hypot(x-u,y-v)<.8 or t['toyPixels']<150:
                flags.append([frame,j,'Marker or source toy missing',mass,x,y,t['toyPixels']])
            stats.update(arc=ref['arc'],sweep=ref['sweep'],center=ref['center'],toyPixels=t['toyPixels'])
        else:
            stats.update(car=ref['carTravel'],post=ref['postTravel'],filter=ref['filterTravel'])
        metrics.append(stats)
    if row['view']==15 and logs[0]['spotAlpha']!=logs[1]['spotAlpha']:
        flags.append([frame,'Unequal 1/120 s exposures'])
    return dict(frame=frame,id=row['id'],view=row['view'],tick=row['tick'],lanes=metrics),flags
