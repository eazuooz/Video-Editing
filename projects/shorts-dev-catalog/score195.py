"""Shot clock for the teddy swing. Steering and elevation are fixed at release."""
from math import hypot, radians, sin, cos
import swing195 as model


VIEWS={j:j//3 for j in range(3,57)}
STAGES=(
    ('straight',0,0,28,70),
    ('',0,0,0,0),('',0,0,0,0),('',0,0,0,0),('',0,0,0,0),
    ('attached',0,0,0,12),
    ('attached',12,35,73,105),
    ('attached',0,36,73,73),
    ('left',0,38,73,73),
    ('straight',0,0,0,0),
    ('straight',0,0,35,70),
    ('half',0,0,0,70),
    ('turn',0,0,73,73),
    ('low',0,0,41,60),
    ('lift',0,0,62,62),
    ('lift',0,0,0,62),
    ('excess',0,0,89,89),
    ('straight',0,0,28,70),
)
PLAN=(8,9,12,13)
SIDE=(6,7)
LOW=(14,15,16,17)
KEYS=tuple((i,60) for i in VIEWS)+((5,30),(7,30),(9,29),(14,29),(15,30),(19,0),
    (22,30),(25,30),(31,29),(37,29),(39,29),(44,1),(45,29),(47,30),(50,30),(55,30))
SWITCH=(9,14,31,37,39,45)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an integer swing cue and phase 0..60')
    v=VIEWS[i]
    stage=STAGES[v-1]
    a,b=stage[1+i%3:3+i%3]
    clock=(a*(60-tick)+b*tick+30)//60
    k=stage[0]
    if i==30 or i==31 and tick<30:
        k='attached'
    if i==36 or i==37 and tick<30:
        k='straight'
    if i==39 and tick<30:
        k='half'
    if i==45 and tick<30:
        k='low'
    depth=0
    if v in (2,3):
        depth=1 if v==2 or i==9 and tick<30 else 3
    return dict(id=i,view=v,tick=tick,clock=clock,kind=k,depth=depth)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        if pose(i,0)['clock']!=pose(i,60)['clock'] or i in (7,13,15,16,17):
            ticks.update((10,20,40,50))
        if pose(i,60)['clock']-pose(i,0)['clock']>=30:
            ticks.update((5,15,25,35,45,55))
        if i==44:
            ticks.update((1,2))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


def lens(row):
    v=row['view']
    if v in PLAN:
        return [540,833,137,1.,0.,0.,1.]
    if v in SIDE:
        return [164,806,91,2/hypot(2,3),3/hypot(2,3),1.,0.]
    if v in LOW:
        return [245 if v==17 else 145,797,55 if v==17 else 117,.45,(1-.45**2)**.5,1.,0.]
    return [540,850,99,1.,0.,cos(radians(55)),sin(radians(55))]


def project(camera,p):
    cx,cy,s,a,b,c,d=camera
    x,y,z=p
    return [cx+s*(a*x+b*z),cy-s*(c*y+d*z)]


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown setup or stale clock')
    f=model.frame(row['kind'],row['clock']) if row['kind'] else None
    if f:
        p=f['pivot']
        f['bottom']=[p[0],p[1]-f['length'],p[2]]
    return f


def payload(row,first=False):
    case=row['kind']
    latch,pivot=model.anchors(case) if case else ([],[])
    return dict(pose=row,latch=list(latch),pivot=list(pivot))
