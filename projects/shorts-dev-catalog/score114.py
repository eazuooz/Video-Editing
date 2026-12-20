"""Cue positions, independent shell114 oracle and orthographic cameras. No engine calls."""
from functools import lru_cache
from math import cos, sin, radians
import shell114 as model

CUES = ((3,6),(7,10),(11,19),(20,22),(23,26),(27,29),(30,32),(33,35),(36,37),(40,43),(44,47))
VIEWS = {i:d for d,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
# The game clock is in logical steps. A tick here only locates a shot for review.
TIMES = {3:(0,0),4:(0,2),5:(2,2.25),6:(2.25,2.25),
         7:(0,0),8:(0,1),9:(0,1),10:(0,1),11:(0,0),12:(0,0),13:(0,1),14:(1,1),
         15:(0,0),16:(0,.5),17:(.5,1),18:(0,0),19:(0,1),20:(0,0),21:(0,1),22:(1,1),
         23:(0,0),24:(0,.25),25:(.25,1),26:(1,1),27:(1,2),28:(2,3),29:(3,3),
         30:(2,2),31:(2,2.25),32:(2.25,2.25),33:(0,2.25),34:(0,1.25),35:(1.25,1.25),
         36:(0,.25),37:(.25,2.25),40:(2.25,2.25),41:(0,1),42:(1,2),43:(2,2.25),
         44:(0,2),45:(2,2.25),46:(0,.5),47:(.5,2.25)}
EXTRA = {4:(7,8,15),5:(59,),21:(14,15,44,45,46),24:(59,),25:(1,12),
         28:(14,15,16,21,22),31:(59,),33:(6,7,33,34,59),34:(11,12,13,59),
         36:(59,),37:(1,6,18,29,59),41:(14,15,16),43:(59,),44:(7,8,15),45:(59,),
         46:(29,31,45),47:(59,)}
KEYS = ((3,30),(5,59),(5,60),(9,60),(10,60),(12,30),(14,30),(17,60),
        (18,30),(19,60),(21,45),(22,30),(24,60),(25,12),(26,30),(27,60),
        (28,15),(29,30),(30,60),(31,59),(32,30),(35,30),(36,60),(37,6),
        (37,60),(41,60),(42,60),(43,60),(44,15),(45,60),(46,45),(47,60))
CASES = ('normal','air','ends','short','zero')


def pose(i,tick):
    if type(i) is not int or i not in VIEWS or type(tick) is not int or not 0<=tick<=60:
        raise ValueError('Expected a tank cue and integer tick from 0 to 60')
    v = VIEWS[i]
    mode = ('tracks' if v==2 else 'speed' if v==3 else 'air' if v==4 else
            'ends' if v==6 else 'short' if i in (34,35) else 'zero' if v==9 else 'normal')
    a,b = TIMES[i]
    gain = 1. if i in (11,12) else 1.25 if i in (13,14) else 2.
    return dict(id=i,tick=tick,view=v,mode=mode,time=a+(b-a)*tick/60,
                lag=int(v in (1,10)),gain=gain,bounded=i not in (13,14,15,16,17),
                reveal=i in (41,42,43,44,45,46,47),trace=tick/60 if i==30 else 1.)


def pilot():
    for i,(a,b) in TIMES.items():
        ticks = {0,30,60} if a!=b or i==30 else {30}
        yield from (pose(i,t) for t in sorted(ticks.union(EXTRA.get(i,()))))


@lru_cache(None)
def simulation(mode):
    if mode not in CASES:
        raise ValueError(mode)
    return model.run({'short':1,'zero':0}.get(mode,3),split=mode!='air',endpoints=mode=='ends')


def proof(mode):
    run = simulation(mode)
    return dict(mode=mode,limit=run.limit,entry=run.entry,contact=run.contact if run.contact is not None else -1.,
                moves=[a for m in run.moves for a in (m.start,m.end,m.depth,m.speed,m.proposed,m.checked,m.stop)],
                casts=len(run.moves)-1 if mode!='ends' else 0,bursts=1,particles=16)


def state(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unexpected shell pose')
    mode,t = row['mode'],row['time']
    a = model.adjust(4,1,row['gain'],bounded=row['bounded'])
    if mode in CASES:
        run = simulation(mode)
        q = run.sample(t,row['lag'])
        return dict(centre=q.centre,picture=q.picture,pictureTime=q.picture_time,
                    remaining=q.remaining,limit=run.limit,score=q.score,splashes=q.splashes,
                    gain=a.applied_gain,speed=a.speed)
    depth = t*a.speed if mode=='speed' else .72
    return dict(centre=depth,picture=depth,pictureTime=t,remaining=-1.,limit=-1.,
                score=0,splashes=0,gain=a.applied_gain,speed=a.speed)


def camera(row,panel):
    """Return full width in cells, depth of centre, yaw, pitch and shot type."""
    v = row['view']
    if panel==0:
        return (12.1,.59,16,9,'tank') if v==3 else (10.8,1.10,16,9,'tank')
    if panel!=1:
        raise ValueError(panel)
    if v==2:
        return 7.,.06,0,0,'tracks'
    if v==3:
        return 9.,0.,0,0,'speed'
    if v in (1,10,11):
        return 7.2,min(1.74,state(row)['picture']+.95),0,0,'side'
    if v==4:
        return 6.,2.05,0,0,'switch'
    if v==5:
        return 6.1,0.,0,0,'surface'
    if v in (6,7):
        return 4.55,2.12,0,0,'switch'
    if v==8:
        return 8.75,1.45,0,0,'range'
    return 11.1,1.10,0,0,'three'


def project(row,panel,x,depth,z=0.):
    width,mid,yaw,pitch,_ = camera(row,panel)
    a,b = radians(yaw),radians(pitch)
    right = x*cos(a)-z*sin(a)
    up = (mid-depth)*cos(b)+(x*sin(a)+z*cos(a))*sin(b)
    return [540+right*1080/width,270-up*1080/width]


def anchors(row,panel):
    q = state(row)
    def at(d,x=0,z=0):
        return project(row,panel,x,d,z)
    path_x = -2.35+row['time'] if row['view']==2 else 0.
    return dict(centreXY=at(q['centre'],path_x),pictureXY=at(q['picture'],path_x),
                lampXY=at(2.91,0,-.10),surfaceXY=at(0),switchXY=at(2),bottomXY=at(2.1),
                airXY=at(-.6,-2.35+4*row['time']),trackXY=at(.72,-2.35+row['time']),
                stopsXY=at(1.75)+at(2.75),tipXY=at(3,1.1),rangeXY=at(q['limit'],1.52))
