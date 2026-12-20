"""Cue-local playback of the independent light-table experiment.

tick is a normalized point on one utterance. clock is an integer simulation
tick. Coordinates in the trace count thirds of a millimetre, so the turning
example's interpolated position is exactly -400. No timing comes from a game.
"""
from functools import lru_cache
import remote130 as model

# Four boundaries per three-line view. D9 changes the history cursor only.
BOUNDS = (
    (23,26,28,31), (24,26,28,30), (30,34,38,42), (30,34,38,42),
    (30,30,31,31), (30,31,31,31), (31,32,33,34), (34,34,34,34),
    (34,34,34,34), (34,34,34,34), (30,31,32,33), (33,34,34,34),
    (30,30,31,31), (34,34,34,34), (34,35,36,37), (37,38,38,38),
    (30,31,32,33), (31,31,31,31),
)
START = {v:3*v+(2 if v>10 else 0) for v in range(1,len(BOUNDS)+1)}
VIEWS = {start+j:v for v,start in START.items() for j in range(3)}
KEYS = tuple((i,tick) for i,tick in (
    (3,0),(5,60),(6,0),(8,60),(9,0),(9,30),(11,60),(12,0),(12,30),(14,60),
    (15,0),(17,60),(20,60),(22,60),(23,60),(26,60),(27,0),(28,60),(29,60),(32,60),
    (35,60),(36,60),(37,60),(38,60),(40,60),(41,0),(43,60),(46,60),(47,0),(49,60),
    (50,60),(52,60),(53,0),(53,60),(54,60),(55,60),(56,0),(57,60),(58,60)))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration line and a normalized integer tick')
    v = VIEWS[i]
    j = i-START[v]
    a,b = BOUNDS[v-1][j:j+2]
    clock = a+((b-a)*tick+30)//60
    stage = j*60+tick
    return dict(id=i,view=v,tick=tick,clock=clock,stage=stage)


def poses():
    # Include every transition even on the 12-step runs and the backwards scan.
    rows = []
    for i,v in VIEWS.items():
        n = 4 if v in (3,4) else 3 if v in (1,9) else 2
        rows.extend(pose(i,t) for t in range(0,61,60//n))
    return rows


def camera(v):
    if v not in START:
        raise ValueError(v)
    if v in (3,4):
        return .7,4.1
    if v in (5,13,14,17,18):
        return -.1,1.9
    if v in (15,16):
        return 0.,3.
    if v in (1,2):
        return 0.,3.6
    return .32,3.35


def unit(x):
    return round(x*3000)


@lru_cache(None)
def _frame(t,turn=False,late=False):
    return model.frame(t,turn=turn,late=late)


@lru_cache(None)
def _trial(turn,late,cover,expiry):
    return model.trial(turn=turn,late=late,cover=cover,up=7 if expiry else 3,
                       tap=-.4 if turn else None)


def expected(row):
    v,k,s = row['view'],row['clock'],row['stage']
    turn,late,cover,expiry = v in (17,18),v in (13,14),v in (11,12),v in (15,16)
    f = _frame(k,turn,late)
    r = _trial(turn,late,cover,expiry)
    shown = f['displayTick']
    # Top and bottom denote the two tracks. Some comparisons inspect a frozen
    # press or an earlier stored state, independent of the current render tick.
    upper,lower = shown,k
    ux,lx = f['displayX'],f['serverX']
    if v in (2,3,4):
        upper,ux = f['latestTick'],f['latestX']
        if v==4:
            lower,lx = shown,f['displayX']
    elif v==5:
        lower,lx = -1,0
    elif v in (7,8,11,12,14,15,16) and k>=31:
        upper,ux = r['displayTick'],r['screen']['x']
    elif v in (9,10):
        upper = 34-(s+10)//20 if v==9 else r['displayTick']
        ux = model.position(upper)
    elif v==13:
        upper,ux = _frame(k)['displayTick'],_frame(k)['displayX']
        lower,lx = shown,f['displayX']
    elif v in (17,18):
        lower,lx = shown,model.position(shown,turn=True)
    if v in (14,15,16):
        lower = upper if upper>=k-model.HISTORY else -1
        lx = model.position(lower) if lower>=0 else 0
    first = k-model.HISTORY
    active = upper if v in (9,10,12,14,15,16) and upper>=first else -1
    top_tap = ((v in (6,7,8,11,12) and k>=31) or (v in (10,18) and s>=30)
               or v in (14,15,16))
    bottom_tap = ((v in (7,8) and k>=34) or (v in (14,18) and s>=30))
    test_x = unit(r['tapX'])
    def mark(x,enabled):
        return int(enabled and abs(unit(x)-test_x)<=900 and (not cover or test_x<1500))
    top_hit = mark(ux,top_tap)
    bottom_hit = mark(lx,bottom_tap)
    top_pass = (v==10 and s>=60) or (v==12 and s>=60) or (v==18 and s>=90)
    bottom_pass = v==14 and s>=90
    bottom_fail = (v==8 and s>=120) or (v==16 and k==38 and s>=60) or (v==18 and s>=150)
    ready = v in (10,12,14,16,18) and (s>=(150 if v==18 else 90 if v==14 else 60))
    moved = [0,0]
    if v in (3,4):
        for t in range(31,k+1):
            for lane,key in enumerate(('latestX','displayX' if v==4 else 'serverX')):
                moved[lane] += int(_frame(t)[key]!=_frame(t-1)[key])
    return dict(latest=f['latestTick'],wanted=f['wantedTick'],shown=shown,
                left=f['fromTick'],right=-1 if f['toTick'] is None else f['toTick'],
                held=int(f['held']),live=unit(f['serverX']),display=unit(f['displayX']),
                upper=upper,lower=lower,ux=unit(ux),lx=unit(lx),first=first,active=active,
                cover=int(cover),hidden=int(cover and unit(lx)-900>=1500),
                tap=test_x,topTap=int(top_tap),bottomTap=int(bottom_tap),
                topHit=top_hit,bottomHit=bottom_hit,topPass=int(top_pass),
                bottomPass=int(bottom_pass),bottomFail=int(bottom_fail),
                movedTop=moved[0],movedBottom=moved[1],
                receipt=r['receiveTick'],pressedAt=r['displayTick'],age=r['rewindAge'],
                decided=int(ready),award=int(ready and r['awarded']),
                expired=int(ready and r['expired']))
