"""133. Map each spoken cue to integer post-dispatch snapshots of the parcel rig."""
from functools import lru_cache
import wait133 as model

# Cue phase 0..60 controls playback, never the admission or expiry clock.
# Each view is three consecutive lines. For the chart the four stops count
# independent trials shown. Its upper example always starts with a tap at 29.
SCENES={
    1: ('none',      (0,24,28,32)),
    2: ('miss',      (24,29,32,40)),
    3: ('retry',     (28,29,32,48)),
    4: ('saved',     (28,29,32,48)),
    5: ('miss',      (0,3,7,8)),
    6: ('retry',     (0,8,8,8)),
    7: ('saved',     (0,0,3,8)),
    8: ('expired',   (25,27,31,32)),
    9: ('edge',      (27,28,32,48)),
    10:('early',     (0,0,32,48)),
    11:('twoSlots',  (27,28,31,32)),
    12:('twoSlots',  (32,47,48,64)),
    13:('oneSlot',   (27,31,32,64)),
    14:('shortQueue',(28,31,36,64)),
    15:('justBefore',(26,27,28,32)),
    16:('justIn',    (27,28,32,48)),
}
VIEWS={i:i//3 for i in range(3,51)}
CHARTS=(5,6,7)
KEYS=tuple((i,60) for i in VIEWS)
PHASES=('lower','open','stow','roll','idle')
REASONS=('', 'busy','full','early','duplicate')


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and integer cue phase 0..60')
    v=VIEWS[i]
    case,stops=SCENES[v]
    a,b=stops[i%3:i%3+2]
    # Leave both edges on screen long enough to see the key event. A cut
    # between cues within each experiment never skips an input tick.
    value=a+((b-a)*min(44,max(0,tick-8))+22)//44
    presses,keep,start,slots=model.CASES[case]
    first,second=(presses+(-1,-1))[:2]
    return dict(id=i,view=v,tick=tick,clock=48 if v in CHARTS else value,
                first=first,second=second,keep=keep,start=start,slots=slots,
                tested=value if v in CHARTS else -1)


def name(row):
    return SCENES[row['view']][0]


def frame(row):
    return model.frame(name(row),row['clock'])


@lru_cache(None)
def _outcomes(view):
    if view not in CHARTS:
        return ()
    presses,keep,start,slots=model.CASES[SCENES[view][0]]
    runs=model.count(keep=keep,repeat=len(presses)>1,start=start,slots=slots)['launches']
    return tuple(r[0] if r else -1 for r in runs)


def table(row):
    # -2 untested, -1 did not start, nonnegative is the actual start tick.
    return [k if j<row['tested'] else -2 for j,k in enumerate(_outcomes(row['view']))]


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Changed inputs or playback mapping')
    s=frame(row)
    q=s['queue']
    def event(key):
        return s[key][0] if s[key] else -1
    return dict(phase=PHASES.index(s['phase']),ready=int(s['ready']),gateOpen=int(s['gateOpen']),
                pressed=event('pressed'),rejected=REASONS.index(s['rejected'][0]['reason']) if s['rejected'] else 0,
                expired=event('expired'),started=event('started'),arrived=event('arrived'),
                pending=[r['id'] for r in q]+[-1]*(2-len(q)),left=[r['left'] for r in q]+[-1]*(2-len(q)),
                lane=s['lane'],target=s['target'],active=s['active'] if s['active'] is not None else -1,
                progress=s['progress'],body=s['body'],box=s['box'],grips=sum(s['grips'],[]),
                wheelDegrees=s['wheelDegrees'],gripOpen=s['gripOpen'],beltTravel=s['beltTravel'],
                onBelt=int(s['onBelt']),released=int(s['released']),stowed=int(s['stowed']),
                launches=table(row))


def poses():
    rows=[]
    for i,v in VIEWS.items():
        cue=[pose(i,t) for t in range(61)]
        key='tested' if v in CHARTS else 'clock'
        times={}
        for r in cue:
            times.setdefault(r[key],[]).append(r['tick'])
        wanted=set(times)
        if v not in CHARTS:
            plan=model.trial(name(cue[0]))
            events={0,12,23,24,26,28,30,32,plan['start']}
            for c in plan['commands']:
                events.update((c['press'],c['at']))
            for r in plan['rolls']:
                events.update((r['start'],r['start']+8,r['end']))
            wanted&=events | {k-1 for k in events}
        ticks={0,60}
        for k in wanted-{cue[0][key],cue[-1][key]}:
            samples=times[k]
            ticks.add(samples[len(samples)//2])
        rows.extend(cue[t] for t in sorted(ticks))
    return rows
