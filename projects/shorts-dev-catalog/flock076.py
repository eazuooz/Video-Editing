"""Small reproducible movement experiment for 076. No measurements of HUMANITY."""
from collections import deque
from heapq import heappop, heappush
from math import dist, floor, hypot

CELLS = frozenset((x,z) for x in range(9) for z in range(9))
ISLAND = frozenset((x,4) for x in range(9) if x!=2)
POND = CELLS-ISLAND
GOAL = (4,8)
START = (4,0)
BERTHS = ((3,8),(5,8))

def neighbours(p, water):
    x,z=p
    for q in ((x,z+1),(x-1,z),(x+1,z),(x,z-1)):
        if q in water:
            yield q

def field(destination=GOAL, water=POND):
    """Unit costs, so the first time we reach a cell from the goal is optimal."""
    if destination not in water:
        raise ValueError('no destination in water')
    steps={destination:0}
    todo=deque([destination])
    while todo:
        p=todo.popleft()
        for q in neighbours(p,water):
            if q not in steps:
                todo.append(q)
                steps[q]=1+steps[p]
    return steps

def follow(p, steps, water=POND):
    if p not in steps:
        return []
    route=[p]
    while steps[p]:
        possible=[q for q in neighbours(p,water) if steps.get(q)==steps[p]-1]
        p=min(possible,key=lambda q:abs(q[0]-4)) if p[1]>4 else possible[0]
        route.append(p)
    return route

def heuristic(p,q):
    return abs(p[0]-q[0])+abs(p[1]-q[1])

def astar(start,target,water=POND):
    """One newly assigned berth can have its own target and exclusions."""
    if start not in water or target not in water:
        return [],0
    seen=0
    todo=[(heuristic(start,target),0,start)]
    costs={start:0}
    via={start:None}
    while todo:
        _,g,p=heappop(todo)
        if g!=costs[p]:
            continue
        seen+=1
        if p==target:
            path=[]
            while p is not None:
                path.append(p)
                p=via[p]
            return path[::-1],seen
        for q in neighbours(p,water):
            if g+1<costs.get(q,float('inf')):
                costs[q]=g+1
                via[q]=p
                heappush(todo,(g+1+heuristic(q,target),g+1,q))
    return [],seen

def curve(lane,u):
    """A pre-drawn cubic Bezier lane starts far away and ends at the shared grid."""
    if lane not in (-1,0,1) or not 0<=u<=1:
        raise ValueError((lane,u))
    offset=3*lane
    v=1-u
    x=offset+4+3*v*v*u*1.9-3*v*u*u*1.2
    return x,-6*v

def scaled(a,t):
    return a[0]*t,a[1]*t

def difference(a,b):
    return a[0]-b[0],a[1]-b[1]

def total(rows):
    return tuple(map(sum,zip(*rows))) if rows else (0.,0.)

def nearby(positions,radius):
    """Exact circular neighbourhood, using bins so remote pairs need not be tested."""
    if radius<=0:
        raise ValueError('positive radius required')
    cells={}
    for k,(x,z) in enumerate(positions):
        cells.setdefault((floor(x/radius),floor(z/radius)),[]).append(k)
    for k,(x,z) in enumerate(positions):
        a,b=floor(x/radius),floor(z/radius)
        ids=[j for i in range(a-1,a+2) for m in range(b-1,b+2)
             for j in cells.get((i,m),()) if j!=k]
        yield sorted(j for j in ids if dist((x,z),positions[j])<radius),len(ids)

def steer(k,positions,velocities,radius=2.,personal=.9):
    """Repulsion inside personal space, velocity matching and local centring."""
    who=list(nearby(positions,radius))[k][0]
    if not who:
        return ((0.,0.),)*3
    me=positions[k]
    away=[]
    for j in who:
        v=difference(me,positions[j])
        d=hypot(*v)
        if 0<d<personal:
            away.append(scaled(v,(personal-d)/d))
        if d==0:
            away.append((personal if k<j else -personal,0.))
    mean_velocity=scaled(total([velocities[i] for i in who]),1/len(who))
    centre=scaled(total([positions[i] for i in who]),1/len(who))
    return total(away),difference(mean_velocity,velocities[k]),difference(centre,me)

def drift(k,positions,velocities,forward=(0.,1.)):
    s,a,c=steer(k,positions,velocities)
    return total([forward,scaled(s,1.5),scaled(a,.4),scaled(c,.25)])

def assign(who,here,active,water=POND):
    """Keep existing assignments. A nearby duck only runs a search for a free slot."""
    if who in active:
        raise ValueError('already assigned')
    if len(set(active.values()))!=len(active) or not set(active.values())<=set(BERTHS):
        raise ValueError('invalid assignments')
    if here not in water or heuristic(here,GOAL)>2:
        return 'flock',[],0
    checks=0
    for berth in sorted(set(BERTHS)-set(active.values()),key=lambda b:(heuristic(here,b),b)):
        path,count=astar(here,berth,water-set(active.values()))
        checks+=count
        if path:
            return 'individual',path,checks
    return 'flock',[],checks

def handoff():
    """Use the same point on either side of both changes in control."""
    steps=field()
    way=follow(START,steps)
    station=next(p for p in way if heuristic(p,GOAL)<=2)
    full={1:BERTHS[0],2:BERTHS[1]}
    wait=assign(3,station,full)
    del full[1]
    move=assign(3,station,full)
    return dict(approach=[curve(0,i/60)for i in range(61)],group=way[:way.index(station)+1],
                station=station,wait=wait,move=move)

FOCUS=((4.,2.),(4.4,2.),(5.,3.),(5.4,2.4),(7.,2.))
HEADINGS=((0.,1.),(.6,.8),(.6,.8),(.6,.8),(-1.,0.))
