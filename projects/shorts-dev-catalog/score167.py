"""Cue clocks sample the original six routes. Positions are recomputed in the editor."""
from functools import lru_cache
import mail167 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
WINDOWS=(
    ('clear',0,0,15,30),('clear',30,60,120,150),
    ('detour',30,60,180,210),('wait',30,60,180,210),
    ('wait',210,270,300,330),('wall',0,10,20,30),
    ('wall',30,60,120,150),('move',20,30,40,50),
    ('move',50,60,75,90),('move',90,94,105,110),
    ('move',110,120,135,150),('move',150,180,195,210),
    ('move',210,225,240,270),('move',30,150,270,300),
    ('full',0,30,60,90),('move',90,100,105,120),
    ('detour',0,0,0,0),('full',30,60,120,150))
ACTIONS=('ready','walk','wait','owner','lift','blocked','delivered')
EXTRA={
    6:(31,59),7:(75,105),10:(74,90,106,134,150,166),11:(195,209),
    13:(178,),14:(181,190,200,209),15:(225,255,269),16:(271,299),
    24:(29,),25:(31,39),26:(41,49),27:(51,59),28:(61,),29:(89,),
    31:(100,104),32:(106,109),33:(111,119),34:(121,),35:(149,),
    36:(160,170,179),37:(181,),38:(209,),39:(220,),40:(230,239),
    41:(241,269),42:(60,90,100,110,120),43:(180,210,240),
    45:(29,),49:(104,),50:(106,110,119)}


@lru_cache(None)
def _path(name):
    return model.report()['trials'][name]['initialPath']


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected demonstration cue and phase')
    view=VIEWS[i]
    name,*times=WINDOWS[view-1]
    a,b=times[i%3:i%3+2]
    t=(a*(60-tick)+b*tick+30)//60
    s=model.frame(name,t)
    return dict(id=i,view=view,tick=tick,clock=t,scene=model.CASES.index(name),
                action=ACTIONS.index(s['action']),person=s['person'],cells=s['cells'],
                box=s['box'],target=s['target'],arrived=s['arrived'] or -1,
                spare=s['free'][0] if len(s['free'])==1 else -1,
                path=list(_path(name)) if view<=3 else [])


def poses():
    out=[]
    for i in CUES:
        ticks={0,30,60}
        for x in EXTRA.get(i,()):
            ticks.add(next(t for t in range(61) if pose(i,t)['clock']==x))
        out.extend(pose(i,t) for t in sorted(ticks))
    return out


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Bad mail stage or time')
    return model.frame(model.CASES[row['scene']],row['clock'])


def elapsed(row):
    t=row['clock'] if row['arrived']<0 else row['arrived']
    return max(0,t-model.START)


def expected(row):
    state=frame(row)
    return dict(person=state['personCm'],boxes=[n for v in state['boxesCm'] for n in v],
                elapsed=elapsed(row),late=state['lateTicks'],count=len(state['cells']))


def project(x,y,z):
    return (170+1.6*x,644+1.28*(z-100)-.96*y)
