"""Read the dock on the same 60 Hz clock as its carrier and gates."""
import switch152 as model

VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)
CASES=["left","left","change","change","left","left","gap","back","down","corner","wrong","left","before","fault","change","pair","none"]
EDGES=(0,60,120,180)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid cue or phase')
    return dict(id=i,view=VIEWS[i],tick=tick,clock=EDGES[i%3]+tick)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Incorrect view or time')
    state=model.sample(CASES[row['view']-1],row['clock'])
    state['routes']=len(state.pop('valid'))
    return state


def poses():
    rows=[]
    for cue,view in VIEWS.items():
        ticks={0,30,60}
        if cue%3==1:
            ticks.update((29,40,41))
        if cue%3==0 and CASES[view-1] in ('change','fault'):
            ticks.update((45,46))
        if cue%3==2:
            ticks.add(40)
        rows.extend(pose(cue,tick) for tick in sorted(ticks))
    return rows
