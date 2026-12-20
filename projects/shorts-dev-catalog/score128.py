"""Episode 128. Reproducible floor coordinates and a separate single-file exit."""
from functools import lru_cache
from math import dist, hypot

import aisle128 as m

CUES = ((3,4),(5,7),(8,9),(10,12),(13,15),(16,17),(18,20),(21,23),(24,25),
        (28,30),(31,33),(34,36),(37,38),(39,41),(42,44),(45,48),(49,50),
        (51,53),(54,56),(57,59),(60,61))
VIEWS = {i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
CLOCK = {3:(0,15),4:(15,20),10:(0,60),11:(60,60),12:(60,60),13:(60,30),
         14:(30,30),15:(30,30),16:(0,60),17:(60,30),
         23:(0,20),24:(20,60),25:(60,120),
         31:(0,8),32:(8,15),33:(15,60),34:(30,30),35:(30,30),36:(30,30),
         37:(0,0),38:(0,6),39:(6,15),40:(15,390),41:(390,780),
         42:(0,0),43:(0,6),44:(6,48),45:(48,63),46:(63,63),47:(63,786),48:(786,786),
         51:(0,15),52:(15,45),53:(45,120),54:(0,15),55:(15,30),56:(30,60),
         57:(0,6),58:(6,23),59:(23,60),60:(0,60),61:(60,144)}
# Align a real sample with the first perpendicular crossing and the two doors.
KNOT = {40:(15,60),47:(5,66),61:(20,84)}
EXTRA = {10:(20,21,29,31,39,40),13:(42,58),16:(15,45),23:(57,),
         33:(19,20,21,40),40:(14,15,16,20,40),41:(58,59),
         45:(40,44,48,52,56),47:(5,6,15,45,59),52:(15,45),53:(24,48),
         55:(20,),56:(29,31),58:(56,),60:(3,57),61:(10,20,22,58)}
KEYS = ((3,60),(4,60),(7,30),(9,30),(10,60),(13,30),(14,30),(16,30),
        (17,60),(19,30),(22,30),(23,60),(25,60),(30,30),(31,60),(32,60),
        (33,20),(33,60),(36,30),(37,0),(40,15),(41,60),(43,60),(44,60),
        (45,44),(46,30),(47,30),(48,30),(50,30),(51,60),(52,60),(53,48),
        (54,60),(55,60),(56,60),(57,60),(58,60),(59,60),(60,0),(60,30),
        (60,60),(61,20),(61,30),(61,60))
HOLD = ((.8,-1.),(0.,1.))
TURNS = ((0,HOLD),(60,((.8,-1.),(0.,-1.))),
         (84,((0.,-1.),(-.8,-1.))),(144,((0.,1.),(-.8,-1.))))
# Walls occupy |x| >= 0.5 where |z| <= 0.6. The outer apron ends at 1.2, 1.4.
HALF_LENGTH = .6
OUTER = (1.2,1.4)


def pocket_frame(k):
    if type(k)!=int or not 0<=k<=144:
        raise ValueError('Expected a queue frame in 0..144')
    for (a,first),(b,last) in zip(TURNS,TURNS[1:]):
        if k<=b:
            u = (k-a)/(b-a)
            return tuple((x+(p-x)*u,z+(q-z)*u) for (x,z),(p,q) in zip(first,last))


def _wall_clearance(a,b):
    """Minimum rim clearance over an axis-aligned segment, including end caps."""
    if a[0]!=b[0] and a[1]!=b[1]:
        raise ValueError('The pocket demonstration uses axial segments')
    x,z = (max(abs(p),abs(q)) for p,q in zip(a,b))
    # On an axial segment, nearest x and z to a wall can occur simultaneously.
    dz = max(0.,min(a[1],b[1])-HALF_LENGTH,-HALF_LENGTH-max(a[1],b[1]))
    wall = hypot(max(0.,m.NARROW/2-x),dz)
    return min(OUTER[0]-x,OUTER[1]-z,wall)-m.RADIUS


def pocket_check():
    """Check every swept segment. Outside the channel, one walker steps aside."""
    gap = wall = float('inf')
    visits = [[],[]]
    for k in range(144):
        a,b = pocket_frame(k)
        c,d = pocket_frame(k+1)
        delta = lambda p,q: (q[0]-p[0],q[1]-p[1])
        gap = min(gap,m.closest(a,b,delta(a,c),delta(b,d))[1]-2*m.RADIUS)
        for j,(p,q) in enumerate(((a,c),(b,d))):
            wall = min(wall,_wall_clearance(p,q))
            if (min(p[1],q[1])<=HALF_LENGTH+m.RADIUS+m.EPS and
                    max(p[1],q[1])>=-HALF_LENGTH-m.RADIUS-m.EPS):
                visits[j].append(k)
    if min(gap,wall)<=m.EPS or not max(visits[1])<min(visits[0]):
        raise ValueError('Unsafe waiting area or simultaneous use')
    passed = sum(z*w>=1.-m.EPS for (x,z),(u,w) in zip(pocket_frame(144),m.HEADINGS[:2]))
    if passed!=2:
        raise ValueError('Both walkers must clear the exit')
    return dict(segments=144,edgeGap=round(gap,9),wallGap=round(wall,9),clearPasses=passed,
                channelSegments=[[min(a),max(a)] for a in visits])


def _positions(mode,k):
    if mode=='still':
        return m.pair_frame(0)
    if mode=='forecast':
        return m.forecast_frame(k)
    if mode=='relative':
        a,b = m.forecast_frame(k)
        return ((0.,0.),(b[0]-a[0],b[1]-a[1]))
    if mode in ('cross','late'):
        return m.crossing_frame(k,delay=6 if mode=='late' else 0)
    if mode=='split':
        return m.pair_frame(k,'screen')+m.pair_frame(k,'right')
    if mode=='narrow':
        return m.pair_frame(k,width=m.NARROW)
    if mode=='pocket':
        return pocket_frame(k)
    return m.pair_frame(k,mode)


@lru_cache(None)
def _track(mode):
    """Walk every 60 Hz step, even when an overview samples the path sparsely."""
    if mode=='pocket':
        pocket_check()
    last = {'still':0,'forecast':60,'relative':60,'cross':780,'late':786,
            'pocket':144}.get(mode,m.PAIR_TICKS)
    path = []
    for k in range(last+1):
        points = _positions(mode,k)
        if k==0:
            travel = (0.,)*len(points)
        else:
            before,lengths = path[-1]
            travel = tuple(s+dist(a,b) for s,a,b in zip(lengths,before,points,strict=True))
        path.append((points,travel))
    return tuple(path)


def _clock(i,tick):
    a,b = CLOCK.get(i,(0,0))
    lo,hi = 0,60
    if i in KNOT:
        t,k = KNOT[i]
        if tick<=t:
            hi,b = t,k
        else:
            lo,a = t,k
    return a+((b-a)*(tick-lo)+(hi-lo)//2)//(hi-lo)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and tick in 0..60')
    v = VIEWS[i]
    k = _clock(i,tick)
    mode = {1:'screen',4:'forecast',5:'forecast',6:'relative',8:'straight',9:'straight',
            11:'right',12:'right',13:'cross',14:'cross',15:'late',16:'late',
            18:'screen',19:'split',20:'narrow',21:'pocket'}.get(v,'still')
    path = _track(mode)
    points,travel = path[k]
    # Velocities are in physical time. Rewinding the forecast does not change
    # its proposal. D12 is a frozen measurement after the full D11 traversal.
    following = points if v==12 or i in (21,22) or k+1==len(path) else path[k+1][0]
    directions = ([u for u in m.HEADINGS for _ in range(m.PER_GROUP)]
                  if len(points)==48 else list(m.HEADINGS[:2])*(len(points)//2))
    def floats(values):
        return [float(round(x,12))+0. for x in values]
    return dict(id=i,view=v,tick=tick,clock=k,
                xs=floats(p[0] for p in points),zs=floats(p[1] for p in points),
                dx=floats(p[0] for p in directions),dz=floats(p[1] for p in directions),
                travel=floats(travel),
                vx=floats((q[0]-p[0])*m.HZ for p,q in zip(points,following)),
                vz=floats((q[1]-p[1])*m.HZ for p,q in zip(points,following)))


def poses():
    return [pose(i,t) for i in VIEWS for t in sorted({0,30,60,*EXTRA.get(i,())})]



@lru_cache(2)
def contacts(delay):
    """First 60 Hz interval containing a contact for each unordered crossing pair."""
    trial = m.crossing_trial(delay=delay)
    ticks = trial['breaks']
    first = {}
    for lo,hi in zip(ticks,ticks[1:]):
        start = m.crossing_frame(lo,delay=delay)
        end = m.crossing_frame(hi,delay=delay)
        dt = hi-lo
        speed = [((x-a)/dt,(z-b)/dt) for (a,b),(x,z) in zip(start,end,strict=True)]
        for i,a in enumerate(start):
            for j in range(i+1,len(start)):
                if (i,j) in first:
                    continue
                args = (a,start[j],speed[i],speed[j])
                if m.closest(*args,dt)[1]>2*m.RADIUS+m.EPS:
                    continue
                # Contact is monotonic on prefixes, even if they later separate.
                left,right = 0,dt
                while left<right:
                    mid = (left+right)//2
                    if m.closest(*args,mid)[1]<=2*m.RADIUS+m.EPS:
                        right = mid
                    else:
                        left = mid+1
                first[i,j] = lo+left
    if len(first)!=trial['contactPairs']:
        raise ValueError('Contact count disagrees with aisle128')
    return tuple(sorted((k,i,j) for (i,j),k in first.items()))
