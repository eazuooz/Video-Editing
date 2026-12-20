"""193. One water mesh clock, an orthographic image and a linked Z/Y section."""
from functools import lru_cache

import raft193 as model

MODEL=model.report()
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,t) for i in VIEWS for t in ((0,30,60) if i in (10,19,22,37,39,51) else (60,)))
WATER,PLATE,KEEP,HIDE,WALL=0x5deaff,0xffbd42,0x75f3b5,0xff7656,0xc6abff
MODES=model.MODES
BASE=400
SCALE=161
PROBE_X=540
Z0,Y0,UNIT=505,806,120


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a glass raft cue and progress 0..60')
    def ramp(a,b):
        return a+((b-a)*tick+30)//60
    v=VIEWS[i]
    k=30
    if i<=5:
        k=10*(i-3)+ramp(0,10)
    elif i<=8:
        k=30+40*(i-6)+ramp(0,40)
    elif 51<=i<=53:
        k=30+40*(i-51)+ramp(0,40)
    elif i>=54:
        k=150
    angle=500
    if i in (22,39):
        angle=ramp(500,250)
    elif 23<=i<=26 or i in (40,41):
        angle=250
    elif i==27:
        angle=ramp(250,500)
    z=0
    if i==9 or 33<=i<=36 or i==41:
        z=-1500
    if i in (10,19,37):
        z={10:ramp(-1500,0),19:ramp(0,-1500),37:ramp(-1500,-750)}[i]
    if i==20:
        z=-1500
    if 21<=i<=26:
        z=-2250
    if i==38:
        z=-750
    if v==16:
        z=1500
    mode=(1 if 16<=i<=26 or i in (33,34,45,46) else
          2 if i==32 or 35<=i<=41 or 47<=i<=54 or i==56 else 0)
    dots=1 if i in (42,43) else 2 if i==44 else 3 if v==15 else 4 if v==16 else 0
    return dict(id=i,view=v,tick=tick,clock=k,slopeMilli=angle,zMilli=z,
                mode=mode,dots=dots,net=6<=i<=11 or 51<=i<=53,
                outline=i in (12,13,15),hatch=i==13,
                ray=24<=i<=41)


def point(x,y,z,slope):
    u,v,_=model.project([x,y,z],slope)
    return 540+(u-540)*SCALE/200,BASE+(v-540)*SCALE/200


@lru_cache(maxsize=3)
def markers(mode):
    """Single comparison clock. The dots are annotations on fixed sample locations."""
    out=[]
    for i in range(20):
        for j in range(24):
            x,z=(i-9.5)/4,(j-11.5)/4
            p=model.sample(x,z,30,MODES[mode],.5)
            xy=point(*p['water'],.5)
            group=(4 if p['blocked'] else 2 if abs(x)<2 and -.75<z<.75 else
                   3 if z<-.75 and p['plate'] else 1)
            out.append((*xy,group,p['visible']))
    return tuple(out)


def state(row):
    k=row['clock']
    slope,z,mode=row['slopeMilli']/1000,row['zMilli']/1000,MODES[row['mode']]
    r=model.sample(0,z,k,mode,slope)
    h=r['water'][1]
    u,v=point(*r['water'],slope)
    return dict(level=h,x=u,y=v,distance=r['depth'],panel=r['plateDepth'] or 0.,
                delta=r['delta'] or 0.,order=r['order'],visible=r['visible'],masked=r['masked'],
                blocked=r['blocked'],sideX=Z0+z*UNIT,sideY=Y0-h*UNIT,
                profile=[v for _,v in model.profile(k)])


def poses():
    rows=[]
    for i in VIEWS:
        dynamic=pose(i,0)
        end=pose(i,60)
        moving=any(dynamic[k]!=end[k] for k in ('clock','zMilli','slopeMilli'))
        ticks={0,30,60}
        if moving:
            ticks.update(range(0,61,5))
        if i in (10,19,37):
            ticks.update((29,31,58,59))
        if i in (22,39):
            ticks.update((39,40,41))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows
