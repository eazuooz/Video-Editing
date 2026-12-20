"""Fixed 60 Hz test clock. The side symbols are enlarged, the hand view preserves disc radii."""
from functools import lru_cache
import return162 as model

VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)+((47,0),(51,60),(52,30),(53,58))
# Each row is (mode index in return162.MODES, metres). Both checked languages share these poses.
THREE=lambda mode: tuple((mode,d) for d in (1,5,9))
LANES=(THREE(2), THREE(0), ((0,9),(2,9)), ((0,9),(2,9)), THREE(2),
       ((2,9),(3,9)), ((2,5),(3,5)), THREE(1), ((1,1),(3,1)), THREE(3),
       ((3,9),), ((3,9),), ((4,9),), ((4,9),), ((4,9),), ((3,9),), ((4,9),), ((4,9),))
BOUNDS=((0,0,0,0), (0,15,75,135), (0,0,15,30), (30,30,90,150), (0,0,0,0),
        (0,18,45,90), (0,30,60,90), (0,45,90,90), (0,18,30,90), (0,15,30,90),
        (0,20,50,90), (0,30,60,90), (0,0,25,50), (50,50,72,90), (0,30,50,90),
        (0,30,60,90), (0,30,60,90), (0,25,50,90))
Y={3:(314,562,810),2:(391,736),1:(399,)}
ORIGIN,STEP=196,84
HAND=(312,735)
SCALE=632


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Need a yo-yo cue and an integer phase in 0..60')
    view=VIEWS[i]
    a,b=BOUNDS[view-1][i%3:i%3+2]
    clock=a+((b-a)*tick+30)//60
    pairs=LANES[view-1]
    focus={3:0,4:-1,5:min(2,tick//20),6:-1,7:0,8:2,9:0,10:1,11:1,
           12:1,13:1,14:1,15:-1,16:-1,17:2,18:0,19:1,20:1,24:-1,25:-1,26:0,
           27:-1,28:1,29:0,31:0,32:2}.get(i,-1)
    return dict(id=i,tick=tick,view=view,clock=clock,focus=focus,
                modes=[p[0] for p in pairs],metres=[p[1] for p in pairs])


def poses():
    samples=[]
    for i,v in VIEWS.items():
        ticks={0,30,60}
        if v in (16,17):
            # A real pose for every 60 Hz sample before the catch and the catch itself.
            ticks.update(range(0,61,2))
        elif i in (5,6,7,8,11,13,14,19,20,22,23,25,28,29,32,38,41,43,44,47,56):
            ticks.update((15,45,59))
        if i==5:
            ticks.update((19,20,39,40))
        samples.extend(pose(i,t) for t in sorted(ticks))
    return samples


@lru_cache(None)
def history(mode,d):
    n=model.profile(mode,d)['catchTick']
    a=[0]
    for t in range(n):
        a.append(a[-1]+int(model.frame(mode,d,t)['separated']))
    return tuple(a)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Changed lane or clock')
    lanes=[]
    t=row['clock']
    for j,(k,d) in enumerate(zip(row['modes'],row['metres'],strict=True)):
        mode=model.MODES[k]
        p=model.profile(mode,d)
        s=model.frame(mode,d,t)
        seen=min(t+1,p['catchTick'])
        lanes.append(dict(catchTick=p['catchTick'],boosted=p['boosted'],caught=s['caught'],
                          justCaught=s['justCaught'],separated=s['separated'],examined=seen,
                          separateCount=history(mode,d)[seen],x=s['x'],z=s['z'],vx=s['vx'],vz=s['vz'],
                          sideX=ORIGIN+STEP*s['z'],sideY=Y[len(row['modes'])][j]-STEP*s['x'],
                          handX=HAND[0]+SCALE*s['x'],handY=HAND[1]))
    return dict(lanes=lanes)
