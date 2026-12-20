"""Deterministic timing, proof geometry and views for the stage arch."""
from functools import lru_cache
from math import cos,radians,sin
import arch187 as model


VIEWS={i:i//3 for i in range(3,57)}
DUAL=(3,6,7,17)
BOARD=(9,10,11,12)
GRAPH=(7,13,14,15,16,17,18)
MOVES=(
    ('mark','',0,0,0,0),
    ('preset_left','',0,29,30,93),
    ('preset_left','preset_right',0,18,30,93),
    ('mark','',0,18,30,60),
    ('preset_left','',18,29,41,93),
    ('left','right',0,18,30,80),
    ('weak','strong',18,29,30,85),
    ('mark','',0,0,0,0),
    ('mark','',0,0,0,0),
    ('mark','',0,0,0,0),
    ('mark','',0,0,0,0),
    ('mark','',0,0,0,0),
    ('support','',0,0,0,0),
    ('support','',18,30,60,77),
    ('support','',77,77,77,77),
    ('support','',78,89,90,147),
    ('support','support',89,90,122,150),
    ('support','',0,30,90,150),
)
SWITCH=(7,28,30,34,35,49)
KEYS=tuple((i,60) for i in VIEWS)+((7,29),(7,30),(10,0),(13,30),(16,5),(16,30),(17,5),
    (22,59),(28,30),(30,29),(34,29),(35,29),(42,0),(49,29),(50,30),(53,30))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an arch cue and an integer phase 0..60')
    v=VIEWS[i]
    stage=MOVES[v-1]
    k=i%3+2
    clock=(stage[k]*(60-tick)+stage[k+1]*tick+30)//60
    host=9 if v==12 or i==35 and tick>=30 else 1
    points=0
    if v in BOARD:
        points=2 if v==9 or i==30 and tick<30 else 5
    return dict(id=i,view=v,tick=tick,clock=clock,kind=stage[0],other=stage[1],
                host=host,points=points)


def poses():
    items=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        a,b=pose(i,0)['clock'],pose(i,60)['clock']
        if b-a>=8 or i in (3,4,5,28,34,35,45,46,47):
            ticks.update((15,45))
        if i in (8,11,13,16,17,20,23,42,43,50,52,53,54,55,56):
            ticks.update((5,10,20,40,50,55))
        if i==22:
            ticks.add(59)
        items.extend(pose(i,t) for t in sorted(ticks))
    return items


@lru_cache(None)
def state(kind,t):
    f=model.frame(kind,t)
    shifts=[[0.,0.,0.] for _ in model.CELLS]
    roots=[-1]*len(shifts)
    for g in f['groups']:
        for k in g['ids']:
            shifts[k]=g['shift']
            roots[k]=g['ids'][0]
    return dict(frame=f,shift=shifts,roots=roots)


def camera(row,j):
    v=row['view']
    if v in DUAL:
        return [286+508*j,765,116,15,10]
    if v in (11,12):
        return [264,749,109,14,9]
    if v==4:
        return [368,807,143,13,11]
    yaw=-16+32*((row['id']-3)*60+row['tick'])/180 if v==1 else 16
    return [540,845,166,yaw,11]


def project(cam,x,y,z=0):
    cx,cy,scale,yaw,elev=cam
    a,b=radians(yaw),radians(elev)
    return [cx+scale*(cos(a)*x-sin(a)*z),
            cy-scale*(sin(b)*(sin(a)*x+cos(a)*z)+cos(b)*y)]


@lru_cache(None)
def local(host,n):
    sites=model.detail(host)['sites'][:n]
    return [model.nearest(model.CELLS[host],sites,j) for j in range(n)]


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown stage pose')
    v,t=row['view'],row['clock']
    kinds=[] if v in (9,10) else [(row['kind'],89 if v==17 else t)]
    if row['other']:
        kinds.append((row['other'],t))
    actors=[]
    for j,(kind,k) in enumerate(kinds):
        e=state(kind,k)
        cam=camera(row,j)
        centres=[]
        for (x,y),(dx,dy,dz) in zip(model.SITES,e['shift']):
            centres.extend(project(cam,x+dx,y+dy,dz))
        actors.append(dict(**e,camera=cam,centres=centres))
    n=row['points']
    return dict(actors=actors,areas=[model.area(poly) for poly in local(row['host'],n)] if n else [])


def payload(row,first=False):
    data=dict(pose=row)
    if first:
        g=model.geometry()
        data.update(cells=[v for poly in g['cells'] for pt in poly for v in pt],
                    outline=[v for pt in g['outline'] for v in pt],
                    sites=[v for pt in model.SITES for v in pt],
                    links=[v for pt in model.MIDPOINTS for v in pt],
                    grades=list(model.GRADES),motif=[v for pt in model.MOTIF for v in pt])
    return data
