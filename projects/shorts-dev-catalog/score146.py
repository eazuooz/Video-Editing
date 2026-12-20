"""Ink press. Each line samples a portion of one three-second model, never a source-game clock."""
from functools import lru_cache

import rim146 as model

SCENES = (
    ('fixed',120,180,180,180),
    ('single',0,35,85,180),
    ('recompute',0,45,95,180),
    ('double',100,130,155,180),
    ('single',0,44,73,180),
    ('single',0,28,72,180),
    ('single',95,110,145,180),
    ('double',34,92,127,180),
    ('wrong',0,10,46,180),
    ('wide',0,27,96,180),
    ('far',0,42,97,180),
    ('miss',105,125,145,180),
    ('miss',151,158,171,180),
    ('fixed',0,24,82,116),
    ('fixed',116,145,157,180),
    ('recompute',0,78,180,180),
    ('double',92,180,180,180)
)
VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or tick not in range(61):
        raise ValueError('Unknown cue or phase')
    mode,*bounds=SCENES[VIEWS[i]-1]
    a,b=bounds[i%3:i%3+2]
    if i==50:
        mode,a,b='double',0,180
    if i==53:
        mode,a,b='fixed',120,180
    clock=a+((b-a)*tick+30)//60
    return dict(id=i,view=VIEWS[i],clock=clock,tick=tick,mode=model.CASES.index(mode),
                focus={4:1,5:2,12:1,13:2,14:1,21:3,22:4,26:2,53:2}.get(i,0))


@lru_cache(None)
def _read(mode,t):
    return model.frame(mode,t)


def frame(row):
    return _read(model.CASES[row['mode']],row['clock'])


def grid(row):
    s=frame(row)
    result=bytearray(1600)
    for tag,key in [(2,'ink'),(3,'paint'),(4,'holes')]:
        if tag==4 and not s['markGaps']:
            continue
        for cell in s[key]:
            result[cell]=tag
    return result


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Scene or clock changed')
    s=frame(row)
    return dict(black=len(s['ink']),gold=len(s['paint']),miss=len(s['holes']) if s['markGaps'] else 0,
                calls=s['calls'],built=s['transforms'],scale=2 if s['case']=='far' else 1)


def poses():
    out=[]
    for i in VIEWS:
        seq=[pose(i,t) for t in range(61)]
        def event(row):
            s=frame(row)
            return s['calls'],s['markGaps']
        ticks={0,30,60}
        for j in range(1,61):
            if event(seq[j-1])!=event(seq[j]):
                ticks.update([j-1,j])
        if i in (3,4,5,24,26,27,46,53):
            ticks.update((15,45))
        out.extend(seq[t] for t in sorted(ticks))
    return out
