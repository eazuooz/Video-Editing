"""Clock alignment for the courier. Each cue reads a continuous portion of its own run."""
import wall174 as model

VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
RUNS=[
 ('twice',0,46,92,136),('low',0,0,0,0),('low',0,0,0,0),
 ('low',0,15,30,60),('high',0,15,29,60),('high',0,15,30,60),
 ('pulse',0,12,31,60),('drop',0,0,1,183),('ground',0,5,30,60),
 ('ground',0,15,30,36),('slip',0,60,72,108),('slip',36,57,80,108),
 ('once',0,32,46,84),('once',84,98,139,216),('twice',0,92,124,148),
 ('retry',36,108,140,147),('retry',147,193,239,288),('twice',0,46,92,148)
]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid cue or phase')
    case,*window=RUNS[VIEWS[i]-1]
    a,b=window[i%3:i%3+2]
    case='ground' if i==33 else case
    t=a+((b-a)*tick+30)//60
    if i==34:
        t=tick
    if i==35:
        t=60+(48*tick+30)//60
    return dict(id=i,view=VIEWS[i],tick=tick,clock=t,caseName=case,**model.frame(case,t))


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Bad sample')
    gate='height' in row
    return dict(gate=gate,x=row['x'],y=row['y'],height=row.get('height',3.7),
                flash=row.get('pulse',False) and row['clock']<31,
                dust=row.get('sliding',False) and row['view']>=12,
                launch=row.get('kick',False),goal=row['exit'],blocked=row.get('blocked',False))


def poses():
    rows=[]
    for i in VIEWS:
        seq=[pose(i,t) for t in range(61)]
        keys={0,15,30,45,60}
        for t in range(1,61):
            a,b=seq[t-1],seq[t]
            if any(a.get(k)!=b.get(k) for k in ('exit','sliding','kick','pulse','blocked')):
                keys.update((t-1,t))
            if b['clock'] in (30,46,76,92,122,135,193,239,282) and b['clock']!=a['clock']:
                keys.add(t)
        rows.extend(seq[t] for t in sorted(keys))
    return rows
