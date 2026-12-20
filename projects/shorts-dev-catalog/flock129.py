"""Episode 129. Local steering on a horizontal flight plane at 60 Hz.

An agent is (x, z, vx, vz) in metres and m/s. Every bird reads the same
snapshot. Angles in the report turn clockwise from +z towards +x.
"""
from collections import defaultdict
from math import atan2, cos, degrees, dist, floor, hypot, isfinite, radians, sin

HZ = 60
SPEED = 2.
SIGHT = 2.
CLOSE = 1.
BUDGET = 2.           # m/s², steering request before constant-speed projection
LOCAL = ('separation','alignment','cohesion')
ORDER = ('separation','goal','alignment','cohesion')
ZERO = (0.,0.)


def bird(x,z,angle=0.):
    a = radians(angle)
    return (float(x),float(z),SPEED*sin(a),SPEED*cos(a))


def bearing(p):
    return degrees(atan2(p[2],p[3]))


def cell(p):
    return floor(p[0]/SIGHT),floor(p[1]/SIGHT)


def grid(rows):
    buckets = defaultdict(list)
    for i,p in enumerate(rows):
        buckets[cell(p)].append(i)
    return dict(buckets)


def neighbours(rows,i,buckets=None):
    """A grid cell is one sight radius wide. Sorting keeps both sums identical."""
    x,z = rows[i][:2]
    if buckets is None:
        others = [j for j in range(len(rows)) if i!=j]
    else:
        a,b = cell(rows[i])
        others = sorted(j for u in range(a-1,a+2) for w in range(b-1,b+2)
                        for j in buckets.get((u,w),()) if j!=i)
    close = [j for j in others if (rows[j][0]-x)**2+(rows[j][1]-z)**2<=SIGHT**2]
    return others,close


def _scale(v,k):
    return v[0]*k,v[1]*k


def _toward(v,length):
    size = hypot(*v)
    return _scale(v,length/size) if size else ZERO


def requests(rows,i,ids,goal=None):
    """Raw accelerations. Separation weakens with distance, vanishing at 1 m."""
    x,z,vx,vz = rows[i]
    sx = sz = ax = az = cx = cz = 0.
    for j in ids:
        a,b,u,w = rows[j]
        dx,dz = a-x,b-z
        d = hypot(dx,dz)
        if 0<d<CLOSE:
            sx -= 4*(CLOSE-d)*dx/d
            sz -= 4*(CLOSE-d)*dz/d
        ax += u-vx
        az += w-vz
        cx += dx
        cz += dz
    n = len(ids) or 1
    seek = ZERO
    if goal is not None and (goal[0],goal[1])!=(x,z):
        u,w = _toward((goal[0]-x,goal[1]-z),SPEED)
        seek = (u-vx,w-vz)
    return dict(separation=(sx,sz),alignment=(2*ax/n,2*az/n),
                cohesion=(4*cx/n,4*cz/n),goal=seek)


def contributions(vectors,rules=LOCAL,method='priority'):
    """Allocate vector lengths, not the magnitude of the partially combined sum."""
    if method not in ('sum','priority') or not set(rules)<=set(ORDER):
        raise ValueError('Unknown rule or method')
    used = {}
    remaining = BUDGET
    for key in ORDER:
        if key not in rules:
            continue
        v = vectors[key]
        if method=='priority':
            amount = min(remaining,hypot(*v))
            v = _toward(v,amount)
            remaining -= amount
        used[key] = v
    if method=='sum':
        total = hypot(*(sum(v[k] for v in used.values()) for k in (0,1)))
        if total>BUDGET:
            used = {key:_scale(v,BUDGET/total) for key,v in used.items()}
    return used


def combine(vectors,rules=LOCAL,method='priority'):
    used = contributions(vectors,rules,method)
    return tuple(sum(v[k] for v in used.values()) for k in (0,1))


def step(rows,rules=LOCAL,method='priority',goal=None,*,use_grid=True):
    buckets = grid(rows) if use_grid else None
    result = []
    for i,(x,z,vx,vz) in enumerate(rows):
        _,ids = neighbours(rows,i,buckets)
        raw = requests(rows,i,ids,goal)
        ax,az = combine(raw,rules,method)
        u,w = _toward((vx+ax/HZ,vz+az/HZ),SPEED)
        result.append((x+u/HZ,z+w/HZ,u,w))
    return tuple(result)


def simulate(rows,ticks,rules=LOCAL,method='priority',goal=None,*,use_grid=True):
    if type(ticks)!=int or ticks<0 or not rows:
        raise ValueError('Expected a nonempty flock and nonnegative integer duration')
    if any(len(r)!=4 or not all(isfinite(x) for x in r) or abs(hypot(*r[2:])-SPEED)>1e-9 for r in rows):
        raise ValueError('Finite planar states at the configured speed required')
    track = [tuple(tuple(r) for r in rows)]
    for _ in range(ticks):
        track.append(step(track[-1],rules,method,goal,use_grid=use_grid))
    return tuple(track)


def initial(scene):
    if scene in ('separation','balance'):
        return (bird(-.25,0),bird(.25,0))
    if scene=='alignment':
        return (bird(-.25,0,-30),bird(.25,0,30))
    if scene=='cohesion':
        return (bird(-.9,0),bird(.9,0))
    if scene in ('turn','isolated','combined','target'):
        # Initial headings only. No bird is forced to hold the turn.
        row = tuple(bird((i-2)*1.5,0,60 if i<2 else 0) for i in range(5))
        return row[:-1]+(bird(8,0),) if scene=='isolated' else row
    if scene=='arrows':
        return bird(0,0),bird(.75,0,60),bird(-.75,1.25,-60),bird(2.1,0,90)
    if scene=='grid':
        return tuple(bird((x-3)*1.5,(z-3)*1.5) for z in range(7) for x in range(7))
    raise ValueError('Unknown flock scene')


def trajectory(scene,ticks=None,*,rules=None,method='priority',use_grid=True):
    """Tuple indexed by tick, then stable ID. Pass rules=() for the control."""
    rows = initial(scene)
    if ticks is None:
        ticks = 30 if scene in LOCAL or scene=='balance' else (
            240 if scene in ('turn','isolated','combined','target') else 0)
    goal = {'arrows':(3.,4.),'target':(4.,9.)}.get(scene)
    if rules is None:
        rules = ((scene,) if scene in LOCAL else ('alignment',) if scene in ('turn','isolated')
                 else ORDER if goal else LOCAL)
    return simulate(rows,ticks,rules,method,goal,use_grid=use_grid)


def _metrics(rows):
    # Use pair angles; max(bearing)-min(bearing) would wrap at +/-180 degrees.
    smallest,largest,widest = float('inf'),0.,0.
    for i,p in enumerate(rows):
        for q in rows[:i]:
            gap = dist(p[:2],q[:2])
            smallest = min(smallest,gap)
            largest = max(largest,gap)
            widest = max(widest,abs((bearing(p)-bearing(q)+180)%360-180))
    return dict(minDistance=round(smallest,6),maxDistance=round(largest,6),
                maxHeadingGap=round(widest,6),headings=[round(bearing(p),6) for p in rows])


def search_trial():
    rows = initial('grid')
    cells = grid(rows)
    direct,local,hits = 0,0,0
    for i in range(len(rows)):
        a,av = neighbours(rows,i)
        b,bv = neighbours(rows,i,cells)
        if av!=bv:
            raise ValueError('Grid missed a neighbour')
        direct += len(a)
        local += len(b)
        hits += len(bv)
    focus = len(rows)//2
    candidates,seen = neighbours(rows,focus,cells)
    return dict(count=len(rows),focus=focus,others=len(rows)-1,spacing=1.5,
                candidates=candidates,neighbours=seen,allTests=direct,localTests=local,
                directedHits=hits,identicalLists=True,includesGridBuild=False)


def report():
    """JSON-native numeric examples. These are counts and trajectories, not timings."""
    pairs = {}
    for rule in LOCAL:
        off = trajectory(rule,rules=())
        on = trajectory(rule)
        pairs[rule] = dict(ticks=len(on)-1,start=_metrics(on[0]),
                           off=_metrics(off[-1]),on=_metrics(on[-1]))
    track = trajectory('turn')
    # A one-degree threshold is easier to see than the first tiny numerical turn.
    ticks = [next((k for k,r in enumerate(track) if bearing(r[i])>1),None) for i in range(2,5)]
    turn = dict(ticks=len(track)-1,initialNeighbours=[neighbours(track[0],i)[1] for i in range(5)],
                probeIds=[2,3,4],firstOverOneDegree=ticks,
                samples=[dict(tick=t,**_metrics(track[t])) for t in (0,30,60,120,180,240)],
                isolatedLastBearing=bearing(trajectory('isolated')[-1][-1]))
    comparisons = {}
    for key,rules in [('off',()),*[(r,(r,)) for r in LOCAL],('combined',LOCAL),('target',ORDER)]:
        run = trajectory('target' if key=='target' else 'combined',rules=rules)
        comparisons[key] = [dict(tick=t,**_metrics(run[t])) for t in (60,120,240)]
    arrows = initial('arrows')
    visible = neighbours(arrows,0)[1]
    proposals = requests(arrows,0,visible,(3.,4.))
    def lists(values):
        return {k:[round(x,9) for x in v] for k,v in values.items()}
    probe = dict(focus=0,neighbours=visible,goal=[3.,4.],raw=lists(proposals),
                 accepted=lists(contributions(proposals,ORDER)))
    v = requests(initial('balance'),0,[1])
    balance = dict(ticks=30,focus=0,requests=lists(v))
    for mode in ('sum','priority'):
        path = trajectory('balance',method=mode)
        balance[mode] = dict(firstTurn=list(combine(v,method=mode)),end=_metrics(path[-1]))
    return dict(hz=HZ,speed=SPEED,radius=SIGHT,separateBelow=CLOSE,accelerationBudget=BUDGET,
                priority=list(ORDER),pairs=pairs,turn=turn,comparisons=comparisons,
                sharedTarget=[4.,9.],arrows=probe,balance=balance,grid=search_trial(),
                assumptions=['Horizontal point agents with equal speed and simultaneous updates.',
                             'No leader or global target in the turn, isolated or combined trials.',
                             'Re-normalise velocity after steering. Exact overlaps have no outward direction.',
                             'Same priorities and weights throughout. No guaranteed spacing or convergence.'],
                measuredTime=False,gameInternals=False)
