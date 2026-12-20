"""Clocked numerical controls. A and B always retain their screen positions."""
from functools import lru_cache
from math import radians,cos,sin
import seed185 as model

VIEWS={i:i//3 for i in range(3,57)}
SINGLE=(1,5,6,7,8)
MACHINE=(2,3,4)
MOVES={4:(0,60),12:(30,60),14:(0,60),27:(0,60),30:(0,60),37:(0,60),
       38:(60,120),40:(0,60),41:(60,120),48:(0,60),49:(60,120),51:(0,60),52:(60,120)}
HOLDS=(60,0,15,60,0,15,30,45,60,60,60,0,0,120,0,120,120,60)
STEPS={3:(60,0),8:(0,15),10:(15,30),17:(0,15),20:(15,30),23:(30,45),25:(45,60),
       34:(30,45),35:(45,60)}
SWITCH=(3,7,8,9,10,11,17,20,23,25,34,35,43,55)
KEYS=tuple((i,60) for i in VIEWS)+tuple((i,29) for i in SWITCH)+(
    (4,0),(4,15),(4,30),(4,45),(37,0),(51,0))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and an integer phase 0..60')
    v=VIEWS[i]
    t=HOLDS[v-1]
    if i in MOVES:
        a,b=MOVES[i]
        t=a+(b-a)*tick//60
    elif i in STEPS:
        t=STEPS[i][tick>=30]
    elif i in (5,11,13,26,31,32,50,53):
        t=120 if i in (50,53) else 30 if i==11 else 60
    elif i==33:
        t=30
    if i==12:
        t=30 if tick<15 else 45 if tick<45 else 60
    kind='shared'
    if v==11 or i==55 and tick>=30 or i==56:
        kind='swap'
    if v in (13,14):
        kind='reverse'
    if v in (15,16):
        kind='split'
    if v==17:
        kind='split_reverse'
    return dict(id=i,view=v,tick=tick,clock=t,kind=kind)


def poses():
    items=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        if i in MOVES:
            ticks.update((14,15,29,44,45,59))
        if i in (7,8,9,10,11,26,28,43,46,47):
            ticks.update((10,20,40,50))
        items.extend(pose(i,t) for t in sorted(ticks))
    return items


@lru_cache(None)
def run(kind,t):
    return model.frame(kind,t)


def register(row):
    i,t=row['id'],row['tick']
    calls=run(row['kind'],row['clock'])['calls']
    if i==7 and t>=30 or i==8 and t<30:
        return 357
    if i==8 and t>=30 or i==9 and t<30:
        return 374
    if i==10 and t>=30 or i==11 and t<30:
        return 1571
    return calls[-1]['value'] if calls else model.SEED


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown island pose')
    i,v,t=row['id'],row['view'],row['clock']
    live=run(row['kind'],t)
    q=live['islands']
    base=run('shared',60)['islands']['A']
    panels=[]
    if v in SINGLE:
        panels=[q['A']]
    elif v==10:
        # Re-run with a fresh 17 instead of consuming the next four draws.
        panels=[q['A'],model.frame('shared',t)['islands']['A']]
    elif v in (11,14,18):
        panels=[base,q['A']]
    elif v in (12,13,15,16,17):
        panels=[q['A'],q['B']]
    maps=[]
    for p in panels:
        h={(x,z):level for x,z,level in p['cells']}
        if v==5 and not h:
            h={(x,z):1 for x in range(-2,3) for z in range(-2,3) if abs(x)+abs(z)<=3}
        maps.append([h.get((k%7-3,k//7-3),0) for k in range(49)])
    diff=[j for j in range(49) if maps[0][j]!=maps[1][j]] if v==14 else []
    return dict(frame=live,panels=panels,grids=maps,diff=diff,
                readout=register(row) if v in MACHINE else -1,
                variants=[r['value']%4 for r in live['calls']] if v==9 else [])


def camera(row,index):
    if row['view'] in SINGLE:
        yaw=22*row['tick']/60 if row['id']==26 else 0
        return (540,568,89,yaw,53 if row['view']==1 else 66)
    return (283+514*index,550,56,0,59)


def project(cam,x,y,z):
    cx,cy,scale,yaw,elev=cam
    a,b=radians(yaw),radians(elev)
    return [cx+scale*(cos(a)*x-sin(a)*z),cy-scale*(sin(b)*(sin(a)*x+cos(a)*z)+cos(b)*y)]


def payload(row,first=False):
    # No pre-rendered islands, draw values or visibility labels. Rebuild in C# independently.
    return dict(pose=row)
