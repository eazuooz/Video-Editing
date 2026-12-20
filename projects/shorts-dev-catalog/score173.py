"""A 60 Hz sweep of one model. The shutter and the depth illustration are independent."""
from functools import lru_cache
from math import cos,radians,sin
import nook173 as model


VIEWS={i:i//3 for i in range(3,57)}
SWITCH=(5,7,25,27,28,31,34,46,48,49)
MOTION=(10,11,13,18,21,23,37,39,43,46,53,55)
KEYS=tuple((i,60) for i in VIEWS)+tuple((i,29) for i in SWITCH)+(
    (18,30),(23,10),(23,30),(37,54),(37,55),(43,30),(53,30),(55,30))
DETAIL=(1,2,9,17,18)
PLAN=(11,12,13,14,15,16)
METERS=(4,5,6,7,8,10,13,15,16)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and an integer phase 0..60')
    v=VIEWS[i]
    kind='contact'
    clock=0
    if v==4:
        kind='clear'
    if v in (6,7,17):
        kind='lift'
        clock=tick if i==18 else 60 if i in (19,20,51,52) else 60-tick if i in (21,53) else 0
    if v in (8,9):
        kind='wall' if i==24 or i==25 and tick<30 else 'corner'
    if v==12:
        kind='pan'
        clock=tick if i==37 else 60 if i==38 else 0
    if v in (13,15,16):
        kind='crop'
    gap=20+3*tick if i==23 else 20
    shade=not (i==5 and tick>=30 or i==6 or i==7 and tick<30 or
               i==27 and tick>=30 or i==28 and tick<30 or i==55 and 15<=tick<45)
    depth=i==34 and tick>=30 or i in (35,36,37,38,42,43,44)
    limited=v==13 or v==15 and (i==45 or i==46 and tick<30) or (
        v==16 and (i==48 and tick>=30 or i==49 and tick<30))
    dense=i==31 and tick>=30 or i==32
    # A moving cursor illustrates screen directions only. It is never used as a GTAO estimate.
    sweep=tick if i==43 else 60 if i==44 else -1
    length=tick if i in (10,11,13) else max(0,2*tick-60) if i==46 else 60
    zoom=tick if i==39 else 60 if v in (13,15,16) else 0
    return dict(id=i,tick=tick,clock=clock,view=v,kind=kind,gap=gap,shade=shade,
                depth=depth,limited=limited,dense=dense,sweep=sweep,length=length,zoom=zoom)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        if i in MOTION:
            ticks.update((5,10,15,20,40,45,50,55,59))
        if i==37:
            ticks.update((53,54,56))
        if i==55:
            ticks.update((14,16,44,46))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


def camera(row):
    v=row['view']
    # x,y of the fixed lab origin in PNG pixels, pixels/m, yaw and elevation in degrees
    if v in PLAN:
        t=row['zoom']/60
        t=t*t*(3-2*t)
        return [480.5-227*t,540.5,440+590*t,0,90]
    if v==9:
        return [622.5,712.5,785,38,28]
    if v==17:
        return [362.5,800.5,1015,35,33]
    if v in DETAIL:
        return [329.5,746.5,1360,35,33]
    if v==3:
        return [351.5,738.5,977,35,33]
    return [435.5,693.5,550,38,27]


def project(cam,p):
    cx,cy,scale,yaw,elevation=cam
    a,b=radians(yaw),radians(elevation)
    x,y,z=p
    return [cx+scale*(x*cos(a)-z*sin(a)),cy-scale*((x*sin(a)+z*cos(a))*sin(b)+y*cos(b))]


@lru_cache(None)
def lab(kind,clock,gap,dense):
    boxes,window=model.room(kind,clock)
    origin=((20-gap)/1000,0.,0.)
    rays=model.directions(16,64) if dense else model.RAYS
    results=[model.cast(boxes,d,origin=origin) for d in rays]
    left,right,near,far=window
    mask=[]
    for r in results:
        x,_,z=r['end']
        mask.append(0 if r['hit'] is None else 1 if left<=x<right and near<=z<far else 2)
    return dict(boxes=[v for box in boxes for v in box['lo']+box['hi']],window=window,
                origin=origin,mask=mask,metres=[r['metres'] for r in results],
                full=sum(bool(k) for k in mask),inside=mask.count(1),
                ends=[r['end'] for r in results],vertical=model.cast(boxes,(0,1,0),origin=origin)['hit'])


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown room pose')
    base=lab(row['kind'],row['clock'],row['gap'],row['dense'])
    cam=camera(row)
    mask=base['mask']
    marks=[int(m==1 or m==2 and not row['limited']) for m in mask] if row['view'] in METERS else []
    return dict(**base,camera=cam,marks=marks,probe=project(cam,base['origin']),
                projected=[v for p in base['ends'][:32] for v in project(cam,p)])


def payload(row,first=False):
    e=expected(row)
    return dict(pose=row,boxes=e['boxes'],window=e['window'],camera=e['camera'])
