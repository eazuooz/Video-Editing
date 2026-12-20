"""Seekable 112 poses and an independent CPU oracle for the Unity mesh log."""
from functools import lru_cache
import json
import mine112 as m

VIEWS = {i:k for k,(a,b) in enumerate(m.CUES,1) for i in range(a,b+1)}
MOVING = {15,18,19,20,21,22,23,24,25,26,31,33,37,38,39,41,42,45,46,47,48,49,51,52}
KEYS = {4:(30,), 7:(30,), 15:(29,30), 18:(29,30), 23:(29,30), 24:(29,30),
        25:(30,), 26:(29,30), 33:(59,60), 37:(29,30),
        45:(9,10,12,13,43,44,46,47,49,50), 46:(9,10,12,13,43,44),
        47:(15,16), 48:(15,16), 49:(59,60), 51:(19,20,29,30), 52:(43,44,45,46)}
# op=0 original, 1 middle stone removed, 2 gravel released, 3 impact, 4 vein removed.
# ops 5..14 record each individual read/save/release, including transient 4-way overlaps.
# mode=0 full mine, 1 local, 2 collector, 3 isolated contact faces.


def smooth(t):
    t = min(max(t,0.),1.)
    return t*t*(3-2*t)


def outward(k):
    if k<10:
        return 19.35 + 4.65*k/10
    if k<44:
        return 24 + 12*(k-10)/34
    return 36 + 5.5*(k-44)/16


def travel(i,tick):
    if i==45 or i==46:
        # At the two crossings the player is already inside the next zone.
        # D11 revisits those very same samples and holds the second transition.
        k = tick if i==45 else min(tick,44)
        x = outward(k)
        op = 4 if k<10 else 5 if k<13 else 6 if k<44 else 7 if k<47 else 8 if k<50 else 9
        return x, op
    if i==47:
        return outward(44+min(tick/5,3)), 7 if tick<16 else 8
    if i==48:
        return outward(47+13*max(0,tick-15)/45), 8 if tick<16 else 9
    if i==49:
        return 41.5-5.4*smooth(tick/60), 9 if tick<60 else 10
    if i==50:
        return 36.1,10
    if i==51:
        return (36.1 if tick<20 else 35.9), 10 if tick<20 else 11 if tick<30 else 12
    if i==52:
        x = 35.9 - 16.55*tick/60
        return x,12 if tick<44 else 13 if tick<46 else 14
    raise ValueError(i)


def pose(i,tick):
    if type(i) is not int or i not in VIEWS or type(tick) is not int or not 0<=tick<=60:
        raise ValueError('Expected a 112 demo line and a tick in 0..60')
    view = VIEWS[i]
    mode = {1:0,6:2,7:3}.get(view,1)
    t = tick/60
    x,op = 19.35,0
    swing, gap, unfold, yaw = 0.,0.,0.,0.
    fall = -1
    if view in (3,4):
        x = 13.35
        op = int(i>15 or (i==15 and tick>=30))
    if view in (5,6):
        x = 16.35
        # D5 slows the same 55 physics ticks over the explanation. D6 repeats
        # their path in a shorter span. No integration depends on output FPS.
        start,stop = (18,23) if view==5 else (24,26)
        q = (i-start)*60+tick-30
        fall = -1 if q<0 else min(55,55*q//((stop-start)*60))
        op = 1 if fall<0 else 2 if fall<55 else 3
    if view==7:
        gap = 1.0 if i==32 else smooth(t) if i==31 else 1-smooth(t) if i==33 else 0.
    if view in (8,9,10):
        op = 3 if i<37 or (i==37 and tick<30) else 4
        unfold = smooth((i-38+t)/1.7)
        if i in (41,42):
            yaw = 22*smooth((i-41+t)/2)
    if i in (15,18,24,37):
        swing = smooth(min(t,1-t)*2)
    if i>=45:
        x,op = travel(i,tick)
    active = -1 if mode==3 else int(x//12)
    return dict(id=i,tick=tick,view=view,mode=mode,op=op,x=x,active=active,
                fall=fall,swing=swing,gap=gap,unfold=unfold,yaw=yaw)


def pilot():
    for i in VIEWS:
        ticks = {0,30,60} if i in MOVING else {30}
        yield from (pose(i,t) for t in sorted(ticks.union(KEYS.get(i,()))))


def snapshot(mine):
    letters = mine.loaded
    b = 'B' in letters
    return dict(resident=letters,counts=[len(mine.mesh.get(k,())) for k in m.CHUNKS],
                cells=[mine.cell('B',p) if b else -1
                       for p in (*m.ROW,m.SUPPORT,m.TOP,m.LAND,m.VEIN)])


@lru_cache(None)
def reference():
    """Re-run the independent binary fixture. Record transient seams as well as stable poses."""
    states = {}
    with m.fixture() as root:
        full = m.Mine(root,all_five=True)
        states[0,0] = snapshot(full)
        for mode in (2,1):
            mine = m.Mine(root,collector=mode==2)
            states[mode,0] = snapshot(mine)
            mine.dig('B',m.ROW[1])
            states[mode,1] = snapshot(mine)
            mine.dig('B',m.SUPPORT)
            states[mode,2] = snapshot(mine)
            path = []
            while mine.active is not None:
                path.append(mine.fall_state()['centerY'])
                mine.tick()
            assert len(path)==55 and mine.pickup==(mode==2)
            states[mode,3] = snapshot(mine)
            if mode==2:
                continue
            mine.dig('B',m.VEIN)
            states[mode,4] = snapshot(mine)
            def mark(op):
                mine._rebuild()
                states[mode,op] = snapshot(mine)
            mine._load('D')
            mark(5)
            mine._release('A')
            mark(6)
            mine._load('E')
            mark(7)
            edits = sorted((m.index(p),v) for p,v in mine.edits['B'].items())
            mark(8)
            mine._release('B')
            mark(9)
            # Capture original B before applying the stored diff. Never show
            # this control as the live gameplay camera.
            mine.data['B'] = bytearray((root/'B.bin').read_bytes())
            mark(10)
            mine._load('B')
            mark(11)
            mine._release('E')
            mark(12)
            mine._load('A')
            mark(13)
            mine._release('D')
            mark(14)
            assert states[1,14]==states[1,4]
            disk = json.loads((root/'B.edits.json').read_bytes())
            assert sorted((m.index((x,y,z)),v) for x,y,z,v in disk)==edits
    states[3,0] = dict(resident='',counts=[0]*5,cells=[-1]*7)
    return states,path,edits


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unexpected 112 pose')
    states,path,_ = reference()
    mode,op = row['mode'],row['op']
    world = states[mode,op]
    who = row['active']
    here = '' if who<0 else m.CHUNKS[who]
    staged = 'B' if op==10 else ''
    retiring = {5:'A',7:'B',8:'B',11:'E',13:'D'}.get(op,'')
    released = {6:'A',9:'B',12:'E',14:'D'}.get(op,'')
    ready = ''.join(k for k in world['resident'] if k not in here+retiring+staged)
    fall = row['fall']
    scatter = 12 if row['gap']>0 else 10
    return dict(world,active=here,ready=ready,staged=staged,retiring=retiring,released=released,
                saved=5 if op>=8 else 0,moving=int(op==2),pickup=int(mode==2 and op==3),
                height=path[fall] if op==2 else -1.,pairFaces=scatter if mode==3 else 0)


def display(row,panel):
    if row['view']==7:
        return 'pair',''
    if panel==0:
        if row['view']>=10:
            x = row['x']
            return 'work',''.join(k for a,k in enumerate(m.CHUNKS)
                                 if x-6<(a+1)*m.W and x+6>a*m.W)
        return 'work',m.CHUNKS[row['active']]
    if row['view'] in (3,4,5,6):
        return 'detail','B'
    if row['view']==8:
        return 'net',''
    if row['view']==12 and (row['id'] in (50,51) or row['op']==10):
        return 'control','B'
    return 'map',expected(row)['resident']
