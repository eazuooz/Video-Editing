"""Bind the dialogue to 60 Hz samples. Prediction and solver passes have their own index."""
from functools import lru_cache
from math import cos, sin, radians, dist
import net179 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
RANGES={1:(0,5,10,20),2:(0,7,10,22),5:(0,5,9,17),10:(0,5,8,9),11:(0,7,10,23),
        12:(0,7,11,20),14:(0,8,10,23),15:(0,0,5,8),17:(0,5,10,18),18:(0,5,8,14)}
RESTART={39:(1,0,25),40:(2,0,8),41:(2,8,21),48:(1,0,25),49:(2,0,21),50:(3,0,19)}
LIVE,BUILD,CLOTH,TUG,SPLIT=range(5)
EXTRA={4:(12,24,48),6:(43,52),7:(50,),8:(45,),17:(15,45),
       21:(29,),24:(29,),25:(12,45),26:(45,),30:(48,),32:(29,),33:(43,52),34:(50,),
       36:(43,52),37:(15,45),39:(15,22,40),40:(35,45),41:(8,18,48),
       42:(38,45,53),43:(15,45),44:(5,20,45),45:(20,40),
       46:(12,24,36,48),47:(20,40),48:(20,27),49:(20,25),50:(13,22,28),
       51:(36,48),52:(12,24,48),53:(15,38),54:(36,48),55:(20,40),56:(10,20,40)}


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    v=VIEWS[i]
    def lerp(a,b):
        return (a*(60-tick)+b*tick+30)//60
    trial=2 if v==10 else 3 if v==11 else int(v in (13,14,15,18))
    shot={14:3,15:4,17:4,18:4}.get(v,2)
    clock=0
    if i in RESTART:
        shot,a,b=RESTART[i]
        clock=lerp(a,b)
    elif v in RANGES:
        clock=lerp(*RANGES[v][i%3:i%3+2])
    mode,stage,angle=LIVE,0,90
    if v==1:
        angle=lerp(*((30,47),(47,63),(63,90))[i%3])
    if v in (3,4):
        mode,stage,angle=BUILD,i-9,0
    if v==5:
        mode,stage,angle=CLOTH,i-15,46
    if 6<=v<=9:
        mode,stage,angle=TUG,-1,0
        if i>=21:
            stage=lerp(*{21:(-1,0),24:(0,1),25:(1,3),26:(3,5)}.get(i,(0,0) if i<24 else (5,5)))
    if i==45:
        angle=lerp(0,52)
    if v==18:
        mode=SPLIT
    return dict(id=i,view=v,tick=tick,clock=clock,trial=trial,shot=shot,
                angle=angle,mode=mode,stage=stage,show=int(mode not in (BUILD,TUG) and i!=45))


def poses():
    return [pose(i,k) for i in CUES for k in sorted({0,30,60,*EXTRA.get(i,())})]


@lru_cache(None)
def _tug():
    return model.tug()['passes']


def frame(row,second=False):
    if row!=pose(row['id'],row['tick']) or second and row['mode']!=SPLIT:
        raise ValueError('Unbound pose')
    trial=model.CASES[row['trial']] if not second else 'fresh'
    f=model.frame(trial,row['clock'],row['shot'])
    if row['mode']==TUG and row['stage']>=0:
        f['points']=[q[:] for q in _tug()[row['stage']]['points']]
    return f


def expected(row,second=False):
    f=frame(row,second)
    def event(k):
        return -1 if f[k] is None else f[k]
    return dict(points=[x for p in f['points'] for x in p],ball=f['ball'],velocity=f['velocity'],
                wear=f['damageNs'],cuts=f['broken'],contact=event('firstContactStep'),
                clear=event('clearStep'),returned=event('returnStep'),depth=f['depth'],
                length=dist(f['points'][14],f['points'][15]))


def camera(row,second=False):
    if row['mode']==SPLIT:
        return 473,729 if second else 351,350
    return 540,510,660


def project(row,point,second=False):
    x,y,z=point
    ox,oy,s=camera(row,second)
    angle=radians(row['angle'])
    return [ox+s*(cos(angle)*x+sin(angle)*z),oy-s*y]
