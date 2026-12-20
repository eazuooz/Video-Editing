"""Eight training robots request one turn each around a fixed practice pad.

All arrive at tick zero. The queue is FIFO, including when the oldest request
is too expensive for the remaining capacity. Scores are fixed test values, not
predicted player damage or a measurement of difficulty.
"""
from math import cos, sin, tau

HZ = 60
HIT = 30
RELEASE = 60
RETRACT = 24
RING = 4.0
PAD = .6
HEAVY = (0,3,6)
LIGHT = (1,2,4,5,7)
ORDER = tuple(range(8))
COST = {'light':2,'heavy':5}
SCORE = {'light':10,'heavy':25}
CASES = dict(free={},one=dict(slots=1),
             light3=dict(slots=3,order=LIGHT+HEAVY),
             heavy3=dict(slots=3,order=HEAVY+LIGHT),
             limit5=dict(budget=5),limit7=dict(budget=7),limit9=dict(budget=9),
             interrupted=dict(slots=1,cancel={0:24}))


def kind(i):
    return 'heavy' if i in HEAVY else 'light'


def schedule(order=ORDER,*,slots=None,budget=None,cancel=None):
    """One permit per granted attack on [start,end). Releases precede grants.

    An interruption happens before any hit due on that tick. A hit that has
    already happened remains counted. An interrupted robot leaves the queue.
    """
    order = tuple(order)
    if not order or any(type(i)!=int or i not in ORDER for i in order) or len(set(order))!=len(order):
        raise ValueError('Expected distinct training robots')
    for limit in (slots,budget):
        if limit is not None and (type(limit)!=int or limit<=0):
            raise ValueError('Use a positive integer limit')
    if budget is not None and any(COST[kind(i)]>budget for i in order):
        raise ValueError('A queued attack cannot fit even when the arena is empty')
    cancel = {} if cancel is None else cancel
    if any(type(i)!=int or i not in order or type(t)!=int for i,t in cancel.items()):
        raise ValueError('Expected interruption ticks for queued robots')
    now = 0
    turns = []
    for i in order:
        name = kind(i)
        cost = COST[name]
        while True:
            active = [r for r in turns if r['end']>now]
            if ((slots is None or len(active)<slots) and
                    (budget is None or cost+sum(r['cost'] for r in active)<=budget)):
                break
            now = min(r['end'] for r in active)
        end = now+RELEASE
        if i in cancel:
            if not now<cancel[i]<end:
                raise ValueError('Interruption must fall inside the live permit')
            end = cancel[i]
        hit = now+HIT if now+HIT<end else None
        turns.append(dict(id=i,kind=name,cost=cost,score=SCORE[name],start=now,
                          end=end,hit=hit,interrupted=i in cancel))
    return tuple(turns)


def trial(case):
    if case not in CASES:
        raise ValueError('Unknown training drill')
    return schedule(**CASES[case])


def duration(turns):
    return max(r['end']+(RETRACT if r['interrupted'] else 0) for r in turns)


def _mix(a,b,t):
    u = t*t*(3-2*t)
    return a+(b-a)*u


def _attack(age):
    """Return phase, radial distance of body, and striker extension in metres."""
    if age<12:
        return 'windup',_mix(RING,4.2,age/12),_mix(.5,.3,age/12)
    if age<HIT:
        t = (age-12)/(HIT-12)
        return 'lunge',_mix(4.2,1.8,t),_mix(.3,1.2,t)
    if age<36:
        return 'strike',1.8,1.2
    t = (age-35)/(RELEASE-35)
    return 'recover',_mix(1.8,RING,t),_mix(1.2,.5,t)


def _robot(turn,tick):
    i,start,end = (turn[k] for k in ('id','start','end'))
    holds = start<=tick<end
    radius,arm = RING,.5
    if tick<start:
        phase = 'waiting'
    elif holds:
        phase,radius,arm = _attack(tick-start)
    elif turn['interrupted'] and tick<end+RETRACT:
        # Withdraw from the last live pose, never from a cancelled hit pose.
        _,a,b = _attack(end-start-1)
        t = (tick-end+1)/RETRACT
        phase,radius,arm = 'withdraw',_mix(a,RING,t),_mix(b,.5,t)
    else:
        phase = 'done'
    angle = tau*i/len(ORDER)
    x,z = sin(angle),cos(angle)
    return dict(id=i,kind=turn['kind'],phase=phase,holds=holds,hitNow=tick==turn['hit'],
                x=x*radius,z=z*radius,dx=-x,dz=-z,extension=arm,
                tipX=x*(radius-arm),tipZ=z*(radius-arm))


def frame(turns,tick):
    """Positions in fixed ID order. Queue and holder lists preserve request order."""
    if type(tick)!=int or not 0<=tick<=duration(turns):
        raise ValueError('Tick outside the drill')
    live = [r for r in turns if r['start']<=tick<r['end']]
    hit = [r for r in turns if r['hit']==tick]
    return dict(tick=tick,robots=[_robot(r,tick) for r in sorted(turns,key=lambda r:r['id'])],
                queue=[r['id'] for r in turns if tick<r['start']],
                grants=[r['id'] for r in turns if tick==r['start']],
                releases=[r['id'] for r in turns if tick==r['end']],
                holders=[r['id'] for r in live],spent=sum(r['cost'] for r in live),
                hits=[r['id'] for r in hit],points=sum(r['score'] for r in hit),
                total=sum(r['score'] for r in turns if r['hit'] is not None and r['hit']<=tick))


def trajectory(case):
    turns = trial(case)
    return tuple(frame(turns,t) for t in range(duration(turns)+1))


def summary(case):
    turns = trial(case)
    options = CASES[case]
    # No change in the counters between consecutive grant/release/hit events.
    ticks = sorted({r[k] for r in turns for k in ('start','hit','end') if r[k] is not None})
    rows = [frame(turns,t) for t in ticks]
    hit_rows = [row for row in rows if row['hits']]
    return dict(slots=options.get('slots'),budget=options.get('budget'),
                order=[r['id'] for r in turns],turns=list(turns),
                peakHolders=max(len(r['holders']) for r in rows),
                peakSpent=max(r['spent'] for r in rows),
                peakHits=max(len(r['hits']) for r in rows),
                peakPoints=max(r['points'] for r in rows),
                strikes=[dict(tick=r['tick'],ids=r['hits'],points=r['points']) for r in hit_rows],
                hitsBefore2s=sum(len(r['hits']) for r in hit_rows if r['tick']<2*HZ),
                pointsBefore2s=sum(r['points'] for r in hit_rows if r['tick']<2*HZ),
                totalHits=sum(len(r['hits']) for r in hit_rows),totalPoints=rows[-1]['total'],
                lastHit=hit_rows[-1]['tick'] if hit_rows else None,
                longestWait=max(r['start'] for r in turns),endTick=duration(turns))


def report():
    return dict(hz=HZ,robotCount=len(ORDER),ringRadius=RING,targetRadius=PAD,
                cost=dict(COST),score=dict(SCORE),heavyIds=list(HEAVY),lightIds=list(LIGHT),
                permitTicks=RELEASE,hitOffset=HIT,firstWindowTicks=[0,2*HZ],
                cases={key:summary(key) for key in CASES},
                assumptions=['Every robot requests one turn at tick 0. FIFO without bypass.',
                             'Half-open permits cover windup through recovery. A strike scores once.',
                             'The fixed target never dodges. Score values are illustrative.',
                             'Weighted capacity limits concurrent commitments, not total score.'],
                measuredTime=False,gameInternals=False)
