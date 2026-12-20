"""137. One cue phase is 0..60. The experiment clock is always an integer at 60 Hz."""
import hearing137 as model

# Four boundaries per three consecutive lines. For the route explanation
# pause time at emission. Only the ruler advances during that pause.
SCENES={
    1: ('clear-walk', (0, 20, 40, 54)),
    2: ('clear-walk', (54, 59, 60, 72)),
    3: ('clear-walk', (60, 60, 60, 60)),
    4: ('clear-quiet',(40, 60, 72, 120)),
    5: ('clear-walk', (40, 60, 72, 120)),
    6: ('clear-run',  (40, 60, 72, 120)),
    7: ('open-walk',  (60, 60, 60, 60)),
    8: ('open-walk',  (60, 72, 100, 120)),
    9: ('open-run',   (40, 60, 72, 72)),
    10:('open-run',   (72, 90, 117, 207)),
    11:('open-run',   (207, 252, 357, 462)),
    12:('open-run',   (462, 507, 567, 597)),
    13:('closed-run', (40, 60, 72, 150)),
    14:('open-nut',   (0, 29, 30, 57)),
    15:('open-nut',   (57, 89, 90, 90)),
    16:('open-nut',   (90, 117, 150, 150)),
    17:('open-nut',   (150, 237, 282, 387)),
    18:('open-nut',   (387, 417, 432, 432)),
}
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
# "shown" is the number of unit edges exposed in the teaching overlay.
# Start counting at the original guard cell. Colour by distance TO the source.
STEPS={3:(0,0,0,6),7:(0,0,0,2),8:(2,10,10,10)}
WIDE=(.30,0.,10.,65.)
CAMERAS={
    2:(3.,.08,2.20,39.),
    10:(-3.,1.14,4.1,56.),
    14:(2.5,.8,5.7,30.),
    15:(2.5,.8,5.7,30.),
    16:(.78,2.34,2.35,52.),
    18:(.50,2.42,3.3,60.),
}
PHASES=('idle','react','pivot','accelerate','cruise','brake','arrived','rolling','braking','parked')
NUT_PHASES=('held','air','rolling','rest')


def name(row):
    return SCENES[row['view']][0]


def frame(row):
    return model.frame(name(row),row['clock'])


def camera(row):
    return CAMERAS.get(row['view'],WIDE)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an integer demonstration cue and phase 0..60')
    v=VIEWS[i]
    case,stops=SCENES[v]
    def between(seq):
        a,b=seq[i%3:i%3+2]
        return a+((b-a)*min(52,max(0,tick-4))+26)//52
    clock=between(stops)
    s=model.frame(case,clock)
    e=s['lastEvent']
    visible=between(STEPS[v]) if v in STEPS else (e['distance'] or 0) if e else 0
    return dict(id=i,view=v,tick=tick,clock=clock,layout=model.LAYOUTS.index(s['layout']),
                mode=tuple(model.REACH).index(s['mode']),shown=visible)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Changed experimental settings or clock')
    s=frame(row)
    e,n=s['lastEvent'],s['nut']
    def wheels(a):
        return dict(motion=PHASES.index(a['phase']),position=[float(a['x']),float(a['z'])],
                    yaw=float(a['yaw']),speed=float(a['speed']),travel=float(a['travel']),
                    rotation=[float(a['leftRad']),float(a['rightRad'])])
    return dict(guard=wheels(s['guard']),delivery=wheels(s['delivery']),
                nutPhase=NUT_PHASES.index(n['phase']) if n else -1,
                nut=[float(n[k]) for k in ('x','y','z','angle')] if n else [],
                emitted=int(bool(s['event'])),remembered=int(bool(e)),source=list(e['source']) if e else [],
                target=list(s['guard']['target'] or ()),reach=e['range'] if e else 0,
                distance=e['distance'] if e and e['route'] else -1,
                route=[k for p in e['route'] for k in p] if e else [],edges=row['shown'],
                heard=int(bool(e and e['heard'])))


def poses():
    # Boundaries always included. Also inspect motion, the approach to first
    # contact, both pivots and the reveal of each 1 m block of the ruler.
    rows=[]
    for i,v in VIEWS.items():
        cue=[pose(i,t) for t in range(61)]
        times={}
        for r in cue:
            key=r['shown'] if v in (3,7,8) and i in (11,23,24) else r['clock']
            times.setdefault(key,[]).append(r['tick'])
        ticks={0,60}
        if len(times)>2:
            ticks.add(30)
        if i in (11,23,24):
            ticks.update(t[len(t)//2] for t in times.values())
        if i in (12,15,18,27,39):
            ticks.add(times[59][0])
        if i in (6,8,30,31,32,33,34,36,44,45,48,49,52,53,54):
            ticks.update((17,43))
        rows.extend(cue[t] for t in sorted(ticks))
    return rows
