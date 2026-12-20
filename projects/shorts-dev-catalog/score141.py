"""Silent signal-panel score. 60 Hz experiment, per-line review phase 0..60."""
from functools import lru_cache

import tiles141 as model

SCENES={
    1:('align',  (0,0,0,0)),
    2:('align',  (0,15,52,60)),
    3:('paint',  (0,30,59,60)),
    4:('paint',  (60,90,120,180)),
    5:('paint',  (180,180,180,180)),
    6:('planes', (0,0,0,0)),
    7:('planes', (0,16,32,64)),
    8:('planes', (64,64,64,64)),
    9:('share',  (0,0,0,0)),
    10:('share', (0,60,120,180)),
    11:('share', (180,180,180,180)),
    12:('share', (180,180,180,180)),
    13:('paint', (180,180,180,180)),
    14:('spill', (0,59,60,60)),
    15:('stamp', (0,59,60,60)),
    16:('isolate',(0,59,60,60)),
    17:('share', (180,180,180,180)),
    18:('align', (0,31,60,60)),
}
VIEWS={i:i//3 for i in range(3,57)}
DETAIL=(6,7,8)
RACK=(9,10,11,12,15,16,17)
KEYS=tuple((i,60) for i in VIEWS)
# D12. Use one previously liberated slot for a new, unreferenced arrow.
ARROW=('00000000','00003000','00003300','03333330',
       '03333330','00003300','00003000','00000000')
EXTRA=model.pack_tile([int(c) for row in ARROW for c in row])
SWATCH=tuple(model.DISPLAY.get(code,-1) for code in range(64))


@lru_cache(maxsize=512)
def _state(case,clock):
    return model.frame(case,clock)


def name(row):
    return SCENES[row['view']][0]


def frame(row):
    return model.frame(name(row),row['clock'])


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected demo cue and phase 0..60')
    v=VIEWS[i]
    case,stops=SCENES[v]
    a,b=stops[i%3:i%3+2]
    phase=min(48,max(0,tick-6))
    clock=a+((b-a)*phase+24)//48
    raw=_state(case,clock)
    focus=(i%3)*48+phase
    arrow=v==12 and focus>=72
    bank=list(raw['bank'])
    if arrow:
        bank.extend(EXTRA)
    # The common rocker toggles at each state change. D12 has a separate
    # clock since its unreferenced demonstration pattern is not a fifth lens.
    motor=(focus-12 if v==12 else clock if case in ('share','paint','spill','stamp','isolate') else 0)
    motor=max(0,min(60,motor)) if v==12 else max(0,motor)
    n,partial=divmod(motor,60)
    x=max(0,(partial-48)/12)
    x=x*x*(3-2*x)
    angle=82.*(1-x if n%2 else x)
    return dict(id=i,view=v,tick=tick,clock=clock,focus=focus,
                bank=bank,names=list(raw['names']),attr=raw['attr'],
                palette=list(raw['palette']),lookup=list(SWATCH),
                slide=raw['plate'][0],lift=raw['plate'][1],angle=angle,
                shown=raw['reveal']['bytesShown'],arrow=int(arrow))


def panel(row):
    return model.read_panel(bytes(row['bank']),bytes(row['names']),row['attr'],bytes(row['palette']))


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Changed position, data or timing')
    raw=_state(name(row),row['clock'])
    n=row['names']
    board=panel(row)
    if any(board[k]!=raw[k] for k in ('choices','indices','colors')):
        raise ValueError('Panel disagrees with the CPU reference')
    slots=len(row['bank'])//16
    if slots!=raw['cost']['slots']+row['arrow']:
        raise ValueError('Unaccounted pattern')
    packed=[sum(line[j]<<(2*(7-j)) for j in range(8))
            for line in (board['indices'][k:k+8] for k in range(0,1024,8))]
    return dict(slots=slots,bytesUsed=16*slots,selector=board['choices'],
                packed=packed,reading=raw['reveal']['combined'][16:24],
                variants=len(set(n)),same=raw['overlap']['equalIndices'],
                sameColor=raw['overlap']['equalColors'])


def poses():
    result=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in (6,7,8,11,13,14,21,22,23,30,31,32,37,43,46,49,54,55):
            ticks.update((18,42))
        if i in (11,37,43,46,49):
            ticks.update((29,31))
        if i in (10,13,14,31,32,42,45,48):
            ticks.add(50)
        result.extend(pose(i,t) for t in sorted(ticks))
    return result
