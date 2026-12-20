"""124. A planar, pass-through contact sensor on a carriage; cm and 60 Hz model ticks.

The 30 pictures are labelled 0..29. Positions interpolate linearly to the next key.
t=30 is only the terminal boundary. The switch gates contact time, not endpoint time.
A touching pair counts. This model records eligibility, not damage, force or response.
"""
import math


HZ, TICKS = 60, 30
ACTIVE = (12, 18)                 # [12,18), including 12 and excluding 18
MID = (TICKS-1)/2
LIMIT = 24.                       # travel limits on a 48 cm rail
HEAD, PAD = 3., 2.                # visible and tested disks have the same radii
TARGET = (0., 3.)                 # the head centre follows y = 0
NORMAL, FAST = 1., 16.            # cm per tick before the rail limits
TRIALS = 10


def finite(*values):
    if not all(type(v) in (int, float) and math.isfinite(v) for v in values):
        raise ValueError('Finite real numbers required')


def position(t, speed=NORMAL):
    """Return the exact interpolated centre of the disk, including during a sweep."""
    finite(t, speed)
    if not 0 <= t <= TICKS or speed <= 0:
        raise ValueError('Invalid motion time or speed')

    def key(k):
        return max(-LIMIT, min(LIMIT, (k-MID)*speed))

    k = math.floor(t)
    return (key(k)+(key(k+1)-key(k))*(t-k), 0.)


def pose(t, target=TARGET, speed=NORMAL):
    finite(*target)
    if len(target)!=2 or t==TICKS:
        raise ValueError('A pose needs a planar target and a time in [0,30)')
    centre = position(t, speed)
    distance = math.dist(centre, target)
    overlap = distance <= HEAD+PAD
    active = ACTIVE[0] <= t < ACTIVE[1]
    return dict(tick=t, seconds=t/HZ, centre=centre, target=target,
                distance=distance, clearance=distance-HEAD-PAD,
                overlap=overlap, active=active, eligible=active and overlap)


def sweep(start, end, target=TARGET, speed=NORMAL, *, gated=True, thin=False):
    """Solve the closed disk inequality on each linear piece of [start,end).

    Clip to the active interval first. At fixed vertical offset y, the contact
    interval on the rail is cx ± sqrt((head+pad)^2-y^2). The centre-line
    control sets only the moving radius to zero. Monotone travel means the
    nonempty pieces form one interval, possibly a single tangency.
    """
    finite(start, end, speed, *target)
    if (not 0<=start<end<=TICKS or speed<=0 or len(target)!=2
            or type(gated) is not bool or type(thin) is not bool):
        raise ValueError('Invalid sweep parameters')
    if gated:
        start, end = max(start, ACTIVE[0]), min(end, ACTIVE[1])
    cx,cy = target
    half2 = ((0 if thin else HEAD)+PAD)**2-cy**2
    if start>=end or half2<0:
        return None
    left, right = cx-math.sqrt(half2), cx+math.sqrt(half2)
    first = None
    for k in range(math.floor(start), math.ceil(end)):
        a,b = max(start,k), min(end,k+1)
        x0,x1 = position(a,speed)[0],position(b,speed)[0]
        if x0>right or x1<left or (x0<x1 and x1==left):
            # b belongs to the next segment. Its left edge may be inactive.
            continue
        if x0==x1:
            enter,leave = a,b
        else:
            scale = (b-a)/(x1-x0)
            enter = a if x0>=left else a+(left-x0)*scale
            leave = b if x1<=right else a+(right-x0)*scale
        if first is None:
            first = enter
        last = leave
    if first is None:
        return None
    return dict(enter=first, leave=last, leaveIncluded=last<end)


def measure(target=TARGET, speed=NORMAL):
    """One pass. Adjacent eligible samples do not represent separate hits."""
    rows = [pose(k,target,speed) for k in range(TICKS)]
    return dict(target=list(target), speed=speed,
                visibleTicks=[r['tick'] for r in rows if r['overlap']],
                sampledTicks=[r['tick'] for r in rows if r['eligible']],
                visible=sweep(0,TICKS,target,speed,gated=False),
                contact=sweep(0,TICKS,target,speed),
                thin=sweep(0,TICKS,target,speed,thin=True),
                sweptTicks=[k for k in range(TICKS) if sweep(k,k+1,target,speed)])


def trials(speed=FAST):
    """Ten equally spaced phases of one full sample interval; omit its duplicate end."""
    a,b = position(14,speed)[0],position(15,speed)[0]
    for j in range(TRIALS):
        x = (a*(TRIALS-j)+b*j)/TRIALS
        yield dict(index=j,phase=j/TRIALS,**measure((x,TARGET[1]),speed))


def report():
    cases = list(trials())
    missed = [c['index'] for c in cases if not c['sampledTicks']]
    centres = [position(k,FAST)[0] for k in (14,15)]
    middle = cases[TRIALS//2]['contact']
    return dict(units='cm, tick, second',hz=HZ,ticks=TICKS,seconds=TICKS/HZ,
                activeHalfOpen=list(ACTIVE),activeSeconds=[k/HZ for k in ACTIVE],
                activeTicks=list(range(*ACTIVE)),midpoint=MID,railLimits=[-LIMIT,LIMIT],
                headRadius=HEAD,targetRadius=PAD,offset=TARGET[1],
                horizontalReach=math.sqrt((HEAD+PAD)**2-TARGET[1]**2),
                touchingCounts=True,oneContactPerPass=True,
                scope='Independent translated disks. No rotation, deformation, response or game measurements.',
                motion='Linear interpolation of rail-clamped integer keys. Tick k covers [k,k+1).',
                xKeys={k:[position(t,v)[0] for t in range(TICKS+1)]
                       for k,v in (('normal',NORMAL),('fast',FAST))},
                normal=measure(),fast=dict(step=FAST,segment14to15=centres,
                    trialCount=TRIALS,spacing=(centres[1]-centres[0])/TRIALS,
                    centreExampleIndex=TRIALS//2,
                    centreContactSeconds=[middle['enter']/HZ,middle['leave']/HZ],
                    endpointDistances=[math.hypot(x,TARGET[1]) for x in centres],
                    sampledHits=TRIALS-len(missed),missedIndices=missed,
                    sweptHits=sum(c['contact'] is not None for c in cases),
                    thinHits=sum(c['thin'] is not None for c in cases),
                    trials=cases),
                controls=dict(before=measure((-8.,3.)),after=measure((8.,3.)),
                              firstTouchAtClose=measure((7.5,3.)),
                              lastTouchAtOpen=measure((-6.5,3.))))


if __name__=='__main__':
    import json
    print(json.dumps(report(),ensure_ascii=False,allow_nan=False,indent=2))
