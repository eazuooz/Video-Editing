"""Square plaza, two simultaneous observers. Distances in test-bench units."""
from functools import lru_cache

import phase148 as model

NAMES=('blue','gold','spectator','pad','beacon','marker')
MODES=('before','faulty','matched','restored')
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
BASE=(345,735)
# Camera coordinates of the centre of each visible teaching object.
# The cart itself has a 108 x 68 footprint. One horizontal unit is one pixel.
HOME,POST,HALF,SPEED=350,650,54,4
HIT,CROSS=48,75
AIM=(14,23,24,25,26,32,34,35,38,40,41,43,44,47,53)
STOPS={4:(0,0,48,60),6:(0,0,48,80),7:(80,100,125,150),9:(0,48,75,150),16:(0,0,75,75)}
CHANGES={5:(0,2),16:(0,1),25:(1,2),37:(0,2),45:(2,3),48:(3,2),52:(0,2),54:(2,3)}


def mode(i,tick):
    if i in CHANGES:
        return CHANGES[i][int(tick>=30)]
    if i<=4 or 6<=i<=15 or i in (36,51):
        return 0
    if 17<=i<=24:
        return 1
    if i in (46,47,55,56):
        return 3
    return 2


def pair(i):
    """Each tuple is a viewer, then the object explicitly being tested."""
    if 30<=i<=32:
        return ((0,1),(1,0))
    if 33<=i<=35:
        return ((1,2),(2,1))
    if i in (7,10,15,16):
        return ((0,1),(2,1))
    if i==8 or 39<=i<=41:
        return ((0,4),(2,4))
    if 36<=i<=38:
        return ((0,3),(2,3))
    if 42<=i<=44 or 51<=i<=54:
        return ((0,5),(2,5))
    return ((0,2),(2,0))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demo cue and integer phase 0..60')
    v=VIEWS[i]
    a,b=STOPS.get(v,(0,0,0,0))[i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    p,q=pair(i)
    return dict(id=i,view=v,tick=tick,clock=t,mode=mode(i,tick),
                viewers=[p[0],q[0]],targets=[p[1],q[1]],
                aim=int(i in AIM),drive=int(v in (4,6,7,9) and i not in (12,18)))


@lru_cache(None)
def matrix(m):
    if type(m)!=int or not 0<=m<=3:
        raise ValueError('Invalid assignment')
    phase=model.report()[MODES[m]]
    return tuple(-1 if a==b else sum((1<<j) for j,on in enumerate(phase[a][b]) if on)
                 for a in NAMES[:3] for b in NAMES)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Mismatched scene or clock')
    bits=matrix(row['mode'])
    groups=([2,2] if row['mode'] in (1,2) else [1,1])+[1,1,3,2]
    visible=[]
    rules=[]
    lock=[]
    for viewer,target in zip(row['viewers'],row['targets']):
        visible.append([int(bool(bits[viewer*6+j]&1)) for j in range(6)])
        rule=bits[viewer*6+target]
        rules.append(rule)
        lock.append(int(bool(rule&4 and row['aim'])))
    request=HOME+row['clock']*SPEED
    touch=POST-2*HALF
    barrier=bool(bits[2]&2)
    x=min(request,touch) if barrier else request
    return dict(groups=groups,relations=list(bits),visible=visible[0]+visible[1],rules=rules,
                locks=lock,want=request,x=x,travel=x-HOME,blocked=int(barrier and request>=touch),
                coincident=int(x==POST),wheelRadians=-(x-HOME)/14.)


def point(state,j,actor):
    x,y=((state['x'],72),(508,-63),(650,72),(350,-60),(852,-78),(680,-88))[actor]
    return x,BASE[j]+y


def poses():
    result=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in CHANGES:
            ticks.update((29,31))
        if i in (13,19,27,28,29,49):
            ticks.update((5,15,45,55,59))
        if i in (20,21,22,23):
            ticks.update((15,45))
        result.extend(pose(i,t) for t in sorted(ticks))
    return result
