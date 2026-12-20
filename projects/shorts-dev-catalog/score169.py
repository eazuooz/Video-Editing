"""Clock and geometric evidence for an original fox on a rigid turntable."""
from functools import lru_cache
import fox169 as model

VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)+((16,29),(16,30),(25,29),(25,30),(32,29),(32,30),
                                  (39,30),(43,30),(46,30),(49,30),(52,30),(56,30))
# 0..5 are the native experiment cases; 6 is a nearest-neighbour enlargement control.
ANGLES={12:(0,0,40,80),13:(80,100,120,120),14:(0,0,60,120),
        15:(0,0,40,80),16:(80,100,120,120)}
SWITCH=(16,22,25,32,55)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a fox cue and a phase from 0 to 60')
    v=VIEWS[i]
    a,b=ANGLES.get(v,(0,0,0,0))[i%3:i%3+2]
    clock=a+((b-a)*tick+30)//60
    k=0
    if v in (3,4):
        k=1
    elif 5<=v<=7:
        k=int(i>16 or i==16 and tick>=30)
    elif v in (8,9):
        k=1+int(i>25 or i==25 and tick>=30)
    elif v==10:
        k=3 if i==32 and tick>=30 else 6
    elif v==11:
        k=6
    elif v in (12,13,15,16):
        k=4
    elif v in (14,17):
        k=5
    elif v==18:
        k=0 if i==54 else 2 if i==55 and tick<30 else 5
        if i==56:
            clock=tick
    focus=-1
    if v<=2:
        focus={4:min(tick//15,3),5:3,6:0,7:3,8:2}.get(i,-1)
    if v in (3,4):
        focus=min(3,tick//15) if i in (11,12) else 0 if i==13 else -1
    if 5<=v<=7:
        focus=2
    if v in (8,9):
        focus=(1+min(5,tick//10)) if i==28 else 1 if i==27 else 6 if i==29 else -1
    opacity=100 if i<=51 or i>=54 else 100-(75*tick+30)//60 if i==52 else 25
    return dict(id=i,tick=tick,view=v,clock=clock,kind=k,focus=focus,
                second=3 if v==11 else 5 if v in (15,16) else -1,
                green=i==22 and tick>=30 or i==23,opacity=opacity,
                wag=tick if i==56 else 0)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        if i in (4,11,12,28,37,38,39,40,43,44,46,47,48,49,52,56):
            ticks.update((10,15,20,40,45,50,59))
        if i in (40,49):
            ticks.add(57)
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


@lru_cache(None)
def pattern(kind,clock=0):
    if kind==6:
        small=pattern(2)
        return tuple(small[(y//2)*32+x//2] for y in range(48) for x in range(64))
    return tuple(model.frame(model.CASES[kind],clock)['indices'])


def swatches(row):
    slot=row['kind']
    colours=list((model.GRAY,model.COLOURS)[slot]) if slot<=1 else list(model.SHADES)
    if row['view'] in (6,7):
        code=(5,24,15) if row['green'] else (29,15,6)
        colours[2]=sum(((channel*255+15)//31)<<(16-j*8) for j,channel in enumerate(code))
    return colours


def scale(row):
    return 14 if row['second']>=0 else 18 if 3<=row['view']<=4 else 22 if row['view'] in (6,7) else 26


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown fox pose')
    t,k,j=row['clock'],row['kind'],row['second']
    deck=[v for point in model.DECK for v in model.project(point,t)]
    sides=[pattern(k,t)] if j<0 else [pattern(k,t),pattern(j,t)]
    return dict(deck=deck,scale=scale(row),colour=swatches(row),
                counts=[[a.count(index) for index in range(8)] for a in sides])


def payload(row,first):
    """Hand off frozen geometry once. Only dual cell comparisons use a per-pose sample grid."""
    entry=dict(pose=row)
    if first:
        entry.update(points=[round(v,8) for p in model.POINTS for v in p],
                     faces=[v for a,b,c,k,part in model.FACES for v in (a,b,c,k,int(part=='brush'))],
                     gray=list(model.GRAY),paint=list(model.COLOURS),shades=list(model.SHADES),
                     four=pattern(0),eight=pattern(2),fine=pattern(3))
    if row['second']>=0:
        entry.update(left=pattern(row['kind'],row['clock']),right=pattern(row['second'],row['clock']))
    return entry
