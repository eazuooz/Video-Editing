"""Toy aisle experiment, in metres and seconds. +x is screen right, +z is up.

Each centre follows straight segments. A contact includes grazing, and a pair
is counted once even if it remains in contact over several frames. The scripted
crossing does not resolve collisions. It tests a formation, not a general planner.
"""
from functools import lru_cache
from math import hypot, isfinite

HZ = 60
RADIUS = .30
SIDE = .50
WIDTH = 1.80
NARROW = 1.00
SPEED = 2.
SHIFT = 15             # frames to step sideways by SIDE
PAIR_TICKS = 2*HZ     # keep observing the blocked pair after the first second
EPS = 1e-9

# IDs 0..11 northbound, 12..23 southbound, 24..35 eastbound, 36..47 westbound.
HEADINGS = ((0,1),(0,-1),(1,0),(-1,0))
PER_GROUP = 12
SPACING = 2
GATE = 2
CROSS_TICKS = round((2*GATE+(PER_GROUP-1)*SPACING)*HZ/SPEED)


def closest(a,b,va,vb,seconds=1.):
    """Closest time and centre distance on the closed interval [0, seconds].

    In the first traveller's frame the other moves from p with velocity v.
    Project the origin onto that line, then clamp to this segment.
    """
    x,z = b[0]-a[0],b[1]-a[1]
    u,w = vb[0]-va[0],vb[1]-va[1]
    if seconds<0 or not all(isfinite(n) for n in (seconds,x,z,u,w)):
        raise ValueError('Expected finite positions, velocities and a nonnegative horizon')
    speed2 = u*u+w*w
    t = max(0.,min(seconds,-(x*u+z*w)/speed2)) if speed2 else 0.
    return t,hypot(x+u*t,z+w*t)


def _velocity(a,b,seconds):
    return (b[0]-a[0])/seconds,(b[1]-a[1])/seconds


def _measure(samples,directions,goal):
    """Check all pairwise line segments, including contact between sample times."""
    ids = range(len(directions))
    best = float('inf')
    contacts = set()
    involved = set()
    for (lo,start),(hi,end) in zip(samples,samples[1:]):
        dt = (hi-lo)/HZ
        velocities = [_velocity(a,b,dt) for a,b in zip(start,end,strict=True)]
        for i in ids:
            for j in range(i+1,len(directions)):
                t,d = closest(start[i],start[j],velocities[i],velocities[j],dt)
                if d<=2*RADIUS+EPS:
                    contacts.add((i,j))
                    involved.update((i,j))
                tick = lo+t*HZ
                if d<best-EPS or (abs(d-best)<=EPS and tick<when-EPS):
                    best,when,who = d,tick,[i,j]
    reached = {i for i,((x,z),(u,w)) in enumerate(zip(samples[-1][1],directions,strict=True))
               if x*u+z*w>=goal-EPS}
    return dict(minCentreDistance=round(best,9),edgeGap=round(best-2*RADIUS,9),
                closestTick=round(when,6),closestIds=who,contactPairs=len(contacts),
                involved=len(involved),reached=len(reached),clearPasses=len(reached-involved))


def _tick(tick,last):
    if type(tick)!=int or not 0<=tick<=last:
        raise ValueError('Tick outside the demonstration')


def forecast_frame(tick):
    """Unbraked proposal, not the positions after the pair's safety check."""
    _tick(tick,HZ)
    z = -1.+SPEED*tick/HZ
    return ((0.,z),(0.,-z))


def _toward(x,goal,step):
    # Avoid an extra tick of drift when the last increment is a rounded third.
    if abs(goal-x)<=step+EPS:
        return goal
    return x+(step if goal>x else -step)


@lru_cache(12)
def _pair(rule,width):
    """Try one shared forward step. If it touches, only move sideways this tick."""
    if rule not in ('straight','screen','right') or not isfinite(width) or width<2*RADIUS:
        raise ValueError('Unknown rule or aisle narrower than a single body')
    bound = min(SIDE,width/2-RADIUS)
    path = [forecast_frame(0)]
    for k in range(1,PAIR_TICKS+1):
        (x,z),other = path[-1]
        if rule=='screen':
            # Both switch at the same screen edge, still facing each other.
            goal = bound if ((k-1+SHIFT)//(2*SHIFT))%2==0 else -bound
        else:
            goal = bound if rule=='right' and z<.5-EPS else 0.
        lateral = _toward(x,goal,SIDE/SHIFT)
        forward = _toward(z,1.,SPEED/HZ)
        xx = lateral if rule=='screen' else -lateral
        va = _velocity((x,z),(lateral,forward),1/HZ)
        vb = _velocity(other,(xx,-forward),1/HZ)
        if closest((x,z),other,va,vb,1/HZ)[1]<=2*RADIUS+EPS:
            forward = z
        path.append(((lateral,forward),(xx,-forward)))
    return tuple(path)


def pair_frame(tick,rule='right',width=WIDTH):
    """Two centres at 60 Hz. straight brakes, screen mirrors, right splits."""
    _tick(tick,PAIR_TICKS)
    return _pair(rule,width)[tick]


def pair_trial(rule='right',width=WIDTH):
    path = _pair(rule,width)
    result = _measure(list(enumerate(path)),HEADINGS[:2],1.)
    result.update(rule=rule,width=width,maxSide=round(max(abs(p[0][0]) for p in path),9),
                  wallGap=round(min(width/2-abs(x)-RADIUS for pair in path for x,z in pair),9),
                  finishTick=next((k for k,p in enumerate(path) if p[0][1]>=1-EPS),None),
                  samples=[dict(tick=k,centres=[[round(x,6)+0.,round(z,6)+0.] for x,z in path[k]])
                           for k in range(0,PAIR_TICKS+1,SHIFT)])
    return result


def crossing_frame(tick,rule='right',delay=0):
    """Four files of twelve. Only the two horizontal files can start late.

    After a quarter second each file holds a parallel course. All return to
    their centre lines in the last quarter second. No collision response.
    """
    if rule not in ('straight','right') or type(delay)!=int or delay<0:
        raise ValueError('Expected straight or right and a nonnegative integer delay')
    _tick(tick,CROSS_TICKS+delay)
    points = []
    for u,w in HEADINGS:
        k = max(0,min(CROSS_TICKS,tick-(delay if u else 0)))
        side = SIDE*min(1,k/SHIFT,(CROSS_TICKS-k)/SHIFT) if rule=='right' else 0.
        for j in range(PER_GROUP):
            along = SPEED*k/HZ-GATE-j*SPACING
            # Local right is (w, -u), unlike a common screen direction.
            points.append((u*along+w*side,w*along-u*side))
    return tuple(points)


def crossing_trial(rule='right',delay=0):
    # These are every change of velocity. No subsampling of a curved path.
    first = crossing_frame(0,rule,delay)
    breaks = sorted({start+t for start in (0,delay)
                     for t in (0,SHIFT,CROSS_TICKS-SHIFT,CROSS_TICKS)})
    tracks = [(t,crossing_frame(t,rule,delay)) for t in breaks]
    directions = [d for d in HEADINGS for _ in range(PER_GROUP)]
    return dict(rule=rule,delayTicks=delay,count=len(first),lastTick=breaks[-1],
                breaks=breaks,**_measure(tracks,directions,GATE))


def report():
    """Small, JSON-native evidence. Use pair_frame/crossing_frame for full traces."""
    a,b = forecast_frame(0)
    va,vb = (0.,SPEED),(0.,-SPEED)
    t,d = closest(a,b,va,vb)
    c,e = forecast_frame(HZ)
    end = hypot(e[0]-c[0],e[1]-c[1])
    return dict(hz=HZ,radius=RADIUS,speedAlongAisle=SPEED,units='m',pairTicks=PAIR_TICKS,
                straightForecast=dict(seconds=1,endpointDistance=end,closestSeconds=t,
                                      closestTick=round(t*HZ),minCentreDistance=d,
                                      endpointContact=end<=2*RADIUS,contact=d<=2*RADIUS),
                aisle=dict(requestedSideGap=2*SIDE,eachShifts=SIDE,shiftTicks=SHIFT,
                           oneSideRoom=round(WIDTH/2-RADIUS,9),
                           widthForTangency=4*RADIUS,narrowMaxCentreGap=round(NARROW-2*RADIUS,9)),
                pairs=dict(straight=pair_trial('straight'),screen=pair_trial('screen'),
                           right=pair_trial(),narrow=pair_trial('right',NARROW)),
                formation=dict(perGroup=PER_GROUP,spacing=SPACING,gate=GATE,
                               headings=[list(d) for d in HEADINGS]),
                crossings=dict(straight=crossing_trial('straight'),right=crossing_trial(),
                               late=crossing_trial(delay=HZ//10)),
                assumptions=['Point centres with a common radius, fixed headings and no inertia.',
                             'The straight forecast ignores braking. The pair trial checks each proposed step.',
                             'Scripted crossing paths continue through any overlap.',
                             'A clear pass reaches the far gate with no contact at any time.'],
                measuredTime=False,gameInternals=False,generalGuarantee=False)
