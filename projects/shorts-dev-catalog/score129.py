"""Independent flight experiments in metres, sampled by logical cue and tick."""
from functools import lru_cache
from math import hypot
import flock129 as f

RANGES = ((4,6),(7,8),(9,11),(14,15),(16,18),(19,20),(21,23),(24,25),(26,27),
          (28,30),(31,32),(33,35),(36,37),(38,39),(40,42),(43,45),
          (48,50),(51,53),(54,57),(58,60))
VIEWS = {i:v for v,(a,b) in enumerate(RANGES,1) for i in range(a,b+1)}
SCENES = ('turn','turn','isolated','separation','separation','alignment','alignment',
          'cohesion','cohesion','combined','target','arrows','balance','balance',
          'balance','balance','grid','grid','grid','turn')
ENDS = (24,120,120,30,30,30,30,30,30,240,240,0,0,30,0,30,0,0,0,60)
KEYS = [(b,60) for a,b in RANGES]+[(8,0),(33,48),(36,0),(52,45),(58,0),(59,0)]
PROBE = f.search_trial()


@lru_cache(None)
def track(view):
    opts = {}
    if view in (1,4,6,8):
        opts['rules'] = ()
    if view==14:
        opts['method'] = 'sum'
    return f.trajectory(SCENES[view-1],ENDS[view-1],**opts)


def pose(i,tick):
    if type(i)!=int or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid cue or sample')
    v = VIEWS[i]
    first,last = RANGES[v-1]
    t = (60*(i-first)+tick)/(60*(1+last-first))
    path = track(v)
    k = round(t*(len(path)-1))
    rows = path[k]
    j = 24 if v in (17,18,19) else 4 if v in (1,2,3,10,11,20) else 0
    visible = f.neighbours(rows,j)[1]
    # Grid membership is a distinct step from the inclusive radius check.
    phase = [int(n in visible) for n in range(len(rows))]
    if v in (17,18,19):
        own = f.cell(rows[j])
        for n,r in enumerate(rows):
            phase[n] = (0 if n==j else 3 if n in visible else 2 if f.cell(r)==own else
                        1 if n in PROBE['candidates'] else 0)
    cols = {name:list(a) for name,a in zip(('xs','zs','vx','vz'),zip(*rows))}
    trails = [path[max(0,k-d)] for d in range(0,61,3)]
    return dict(id=i,view=v,tick=tick,clock=k,focus=j,phase=phase,
                historyX=[r[0] for snap in trails for r in snap],
                historyZ=[r[1] for snap in trails for r in snap],
                wing=round(240*t) if len(path)==1 else k,**cols)


def poses():
    keys = {(i,t) for i in VIEWS for t in (0,30,60)}
    for i in (7,8,30,32,58,59):
        keys.update((i,t) for t in (6,15,33,45,54))
    keys.update(KEYS)
    return [pose(*p) for p in sorted(keys)]
