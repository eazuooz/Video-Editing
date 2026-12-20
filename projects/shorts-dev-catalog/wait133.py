"""A 60 Hz parcel robot. One button edge requests one lane to the right.

Tick 0 starts the drop. Tick 32 is the first possible roll start. A retained
edge at p may start at p+keep, but expires *before* dispatch at p+keep+1.
keep=0 is immediate only. All numbers are choices for this teaching model.
"""
from math import degrees

HZ = 60
DROP = 24
OPEN = 28
READY = 32
ROLL = 16
PITCH = 1.20
RADIUS = .24
BODY_Z = -.70
BELT_Y = .46
BELT_STEP = .008
BOX = (.38,.30,.34)
BOX_Z = .32
TABLE = tuple(range(25,33))
REPEAT = 3

# Each entry is (press ticks, retention in ticks, first accepted tick, pending slots).
CASES = {
    'none':((),4,0,1),
    'miss':((29,),0,0,1),
    'retry':((29,32),0,0,1),
    'now':((32,),0,0,1),
    'after':((33,),0,0,1),
    'saved':((29,),4,0,1),
    'expired':((27,),4,0,1),
    'edge':((28,),4,0,1),
    'early':((0,),32,0,1),
    'gate':((0,),32,28,1),
    'justBefore':((27,),32,28,1),
    'justIn':((28,),32,28,1),
    'lateGate':((28,),4,30,1),
    'oneSlot':((28,31),32,28,1),
    'twoSlots':((28,31),32,28,2),
    'shortQueue':((28,31),4,28,2),
    'duplicate':((28,28),32,28,2),
}


def _tick(t):
    if type(t)!=int or t<0:
        raise ValueError('Expected a nonnegative integer tick')


def schedule(presses,*,keep=4,start=0,slots=1):
    """FIFO with no overwrite. Slots count pending commands, not an ongoing roll.

    At each tick finish any old roll, expire stale edges, accept new edges,
    then consume at most one. Equal-tick reports of this one button are a
    single edge. A distinct later press during a roll may queue independently.
    """
    _tick(keep)
    _tick(start)
    if type(slots)!=int or slots not in (1,2):
        raise ValueError('The comparison uses one or two pending slots')
    presses = tuple(presses)
    for p in presses:
        _tick(p)
    if any(a>b for a,b in zip(presses,presses[1:])):
        raise ValueError('Presses must be chronological')
    rows = [dict(id=i,press=p,last=p+keep,expires=p+keep+1) for i,p in enumerate(presses)]
    pending,rolls = [],[]
    free = READY
    i = 0
    # Jump only between input, expiry and dispatch events. No dependence on
    # render rate and no long frame array for a late input.
    while i<len(rows) or pending:
        times = [rows[i]['press']] if i<len(rows) else []
        if pending:
            times += [free,pending[0]['expires']]
        k = min(times)
        while pending and pending[0]['expires']<=k:
            pending.pop(0).update(status='expired',at=k)
        while i<len(rows) and rows[i]['press']==k:
            row = rows[i]
            if i and presses[i-1]==k:
                row.update(status='duplicate',at=k)
            elif k<start:
                row.update(status='early',at=k)
            elif keep==0 and k<free:
                row.update(status='busy',at=k)
            elif len(pending)==slots:
                row.update(status='full',at=k)
            else:
                pending.append(row)
            i += 1
        if pending and k>=free:
            cmd = pending.pop(0)
            cmd.update(status='used',at=k)
            free = k+ROLL
            lane = len(rolls)
            rolls.append(dict(id=cmd['id'],press=cmd['press'],start=k,end=free,
                              wait=k-cmd['press'],source=lane,target=lane+1))
    end = max(free,presses[-1] if presses else 0)
    return dict(keep=keep,start=start,slots=slots,commands=rows,rolls=rolls,end=end)


def trial(case):
    if case not in CASES:
        raise ValueError('Unknown robot demonstration')
    taps,keep,start,slots = CASES[case]
    return schedule(taps,keep=keep,start=start,slots=slots)


def _ease(t):
    t = max(0.,min(t,1.))
    return t*t*(3-2*t)


def _robot(k,lane,progress):
    # X runs across the belts. The parcel follows belt 0 towards +Z, while
    # the wheels turn about -Z on a separate floor strip in front of the belts.
    x = PITCH*(lane+_ease(progress))
    box_y = BELT_Y+BOX[1]/2+.42*(1-_ease(k/DROP))
    box_z = BOX_Z+max(0,k-DROP)*BELT_STEP
    gap = _ease((k-DROP)/(OPEN-DROP))
    stow = _ease((k-OPEN)/(READY-OPEN))
    grip_x = BOX[0]/2+.025+.080*gap
    grip_y = box_y+(.40-box_y)*stow
    grip_z = BOX_Z+(BODY_Z-BOX_Z)*stow
    return dict(body=[x,RADIUS,BODY_Z],wheelDegrees=-degrees(x/RADIUS),
                box=[0.,box_y,box_z],onBelt=k>=DROP,released=k==DROP,
                grips=[[x+side*grip_x,grip_y,grip_z] for side in (-1,1)],
                gripOpen=gap,stowed=k>=READY,beltTravel=k*BELT_STEP)


def frame(plan,tick):
    """Pure post-dispatch snapshot. Positions are metres at the tick boundary.

    'gateOpen' only checks the admission start, independent of free slots.
    'ready' is availability immediately before dispatch. A starting roll has
    progress zero at its first sample and reaches the next belt at start+16.
    'queue' lists only commands still pending at the end of this tick.
    """
    _tick(tick)
    if isinstance(plan,str):
        plan = trial(plan)
    k = tick
    cmds,rolls = plan['commands'],plan['rolls']
    lane = sum(r['end']<=k for r in rolls)
    live = next((r for r in rolls if r['start']<=k<r['end']),None)
    progress = (k-live['start'])/ROLL if live else 0.
    phase = ('lower' if k<DROP else 'open' if k<OPEN else 'stow' if k<READY
             else 'roll' if live else 'idle')
    ready = k>=READY and (live is None or live['start']==k)
    queue = [dict(id=c['id'],press=c['press'],age=k-c['press'],left=c['last']-k)
             for c in cmds if c['press']<=k<c['at']]
    return dict(tick=k,phase=phase,ready=ready,gateOpen=k>=plan['start'],
                pressed=[c['id'] for c in cmds if c['press']==k],
                rejected=[dict(id=c['id'],reason=c['status']) for c in cmds
                          if c['at']==k and c['status'] not in ('used','expired')],
                expired=[c['id'] for c in cmds if c['status']=='expired' and c['at']==k],
                started=[r['id'] for r in rolls if r['start']==k],
                arrived=[r['id'] for r in rolls if r['end']==k],
                queue=queue,lane=lane,target=lane+int(live is not None),
                active=live['id'] if live else None,progress=progress,
                **_robot(k,lane,progress))


def summary(plan):
    if isinstance(plan,str):
        plan = trial(plan)
    return dict(keep=plan['keep'],start=plan['start'],slots=plan['slots'],
                presses=[c['press'] for c in plan['commands']],
                outcomes=[c['status'] for c in plan['commands']],
                resolved=[c['at'] for c in plan['commands']],
                launches=[r['start'] for r in plan['rolls']],lanes=len(plan['rolls']),end=plan['end'])


def count(*,keep,repeat=False,start=0,slots=1):
    """Enumerate eight chosen input rows. An extra roll never adds a success."""
    if type(repeat)!=bool:
        raise ValueError('Choose single or repeated presses')
    launches = []
    for p in TABLE:
        taps = (p,p+REPEAT) if repeat else (p,)
        result = schedule(taps,keep=keep,start=start,slots=slots)
        launches.append([r['start'] for r in result['rolls']])
    return dict(keep=keep,repeat=repeat,start=start,slots=slots,rows=len(TABLE),
                anyRoll=sum(bool(xs) for xs in launches),
                onTime=sum(xs[:1]==[READY] for xs in launches),
                extraRoll=sum(len(xs)>1 for xs in launches),launches=launches)


def report():
    return dict(hz=HZ,drop=DROP,gripsOpen=OPEN,ready=READY,rollTicks=ROLL,
                lanePitch=PITCH,radius=RADIUS,boxSize=list(BOX),beltY=BELT_Y,beltStep=BELT_STEP,
                cases={key:summary(key) for key in CASES},firstPresses=list(TABLE),
                repeatAfter=REPEAT,table=[count(keep=k,repeat=r) for k in (0,4,32) for r in (False,True)],
                twoSlotRepeats=[count(keep=k,repeat=True,slots=2) for k in (4,32)],
                startAt28=count(keep=32,start=28),
                assumptions=['Only one button edge per tick. No held-button repeat.',
                             'The oldest retained press wins. Age equal to keep is still valid.',
                             'Expire, enqueue, then dispatch. A full queue rejects the new edge.',
                             'Any roll counts once per row. On time means a start at tick 32.',
                             'Eight chosen inputs. No player statistics or game measurements.'],
                measuredPlayers=False,gameInternals=False)


if __name__=='__main__':
    import json
    print(json.dumps(report(),indent=2,allow_nan=False))
