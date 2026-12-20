"""Camera and sampling score for a single tank or an equal-scale pair."""
from functools import lru_cache
from math import cos, radians, sin

import axis158 as model

VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
CENTRES=(277,803)
GROUND=828
MODES=((1,), (0,), (0,), (0,), (1,), (0,1), (0,1), (0,1), (0,1),
       (1,), (1,2), (2,), (1,2), (1,2), (1,2), (1,2), (1,2), (1,2))
CLOCK={1:(0,30,90,120),5:(0,30,90,120),12:(0,30,90,120)}
SWITCH=(4,16,42,49,56)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected one tank cue and integer phase 0..60')
    v=VIEWS[i]
    a,b=CLOCK.get(v,(120,)*4)[i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    modes=list(MODES[v-1])
    # 0 profile, 1 one-metre section, 2 cap, 3 cap and front band
    detail=0 if v in (1,8,9,11,13,18) else 1 if v in (4,5) else 2 if v==14 else 3
    if i==42 and tick<30:
        detail=0
    if i==56 and tick>=30:
        detail=3
    marks=(1 if i in (7,8,21,22,23,48) or i==49 and tick<30 else
           2 if 49<=i<=53 else 0)
    axis=i-8 if v==3 else 0
    selected=(1 if i in (24,34,39,43,50) else
              2 if i in (26,28,29,35,40,44,51,52,53) else 0)
    az=pitch=0
    scale=70 if len(modes)==2 else 76
    if v in (2,3):
        u=tick/60 if i==6 else 1
        az,pitch,scale=round(29*u),round(21*u),106
    elif v in (6,7):
        az,pitch,scale=29,21,64
    elif v==10:
        az,pitch,scale=14+round(((i-30)*60+tick)*.2),18,78
    elif v in (15,16,17):
        u=tick/60 if i==45 else 1
        az,pitch=round(29*u),round(21*u)
    elif v==12:
        scale=70
    return dict(id=i,view=v,tick=tick,clock=t,modes=modes,az=az,pitch=pitch,
                scale=scale,detail=detail,marks=marks,axis=axis,selected=selected)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        if i in (4,6,16,30,31,32,36,37,38,45):
            ticks.update((15,45))
        if i in (36,37,38):
            ticks.update((1,59))
        if i==37:
            ticks.update((5,10,20,25,35,40,50,55))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


@lru_cache(256)
def _body(mode,t):
    return model.frame(model.CASES[mode],t)


def project(row,j,point):
    x,y,z=point
    a,b=radians(row['az']),radians(row['pitch'])
    cx=CENTRES[j] if len(row['modes'])==2 else 540
    return [cx+row['scale']*(z*cos(a)-x*sin(a)),
            GROUND-row['scale']*(y*cos(b)-(x*cos(a)+z*sin(a))*sin(b))]


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Modified camera, geometry or phase')
    def flat(points):
        return [v for point in points for v in point]
    results=[]
    for j,k in enumerate(row['modes']):
        f=_body(k,row['clock'])
        def screen(points):
            return flat(project(row,j,p) for p in points)
        results.append(dict(local=f['localSize'][:],centre=f['centre'][:],angle=f['angleX'],
                            volume=f['bodyVolume'],gap=f['clearance'],side=flat(f['sideZY']),
                            tip=f['cap']['tip'][:],normal=f['cap']['axis'][:],
                            points=flat(f['marks']),posts=flat(f['postTops']),
                            contacts=sum(f['padsTouch']),aligned=sum(f['marksMeet']),
                            tipXY=project(row,j,f['cap']['tip']),screenMarks=screen(f['marks']),
                            screenPosts=screen(f['postTops'])))
    return dict(vessels=results)
