"""Map and camera share one original mesh. The omissions in cue 53 are deliberate."""
from functools import lru_cache
import sight154 as model

VIEWS={k:k//3 for k in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
NAMES=('wall','west','left','middle','right')
CLOCK={1:(120,120,90,0),6:(0,0,0,6),7:(6,22,37,44),8:(44,84,114,120),
       16:(0,30,60,60),17:(60,120,120,120)}
# Which list reaches the perspective pass: all, frustum, wall, front faces.
STAGES=(0,0,0,0,0,1,1,1,1,1,1,2,2,2,3,3,3,3)
TRANSITIONS={8:(0,1),10:(0,1),34:(1,2),53:(3,4)}


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and integer phase 0..60')
    v=VIEWS[i]
    a,b=CLOCK.get(v,(0,)*4 if v<=5 else (120,)*4)[i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    stage=STAGES[v-1]
    if i in TRANSITIONS:
        stage=TRANSITIONS[i][int(tick>=30)]
    elif i in (11,36):
        stage=1
    elif i==35:
        stage=2
    elif i==44:
        stage=3
    angle=0 if i<42 else 3*tick if i==42 else 180
    return dict(id=i,view=v,tick=tick,clock=t,lower=int(v>=16),stage=stage,angle=angle,
                two=int(i==47 or i==46 and tick>=30))


@lru_cache(256)
def _frame(lower,tick):
    return model.frame('lower' if lower else 'turn',tick)


def frame(row):
    return _frame(row['lower'],row['clock'])


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Changed camera, mode or demonstration phase')
    f=frame(row)
    values=list(f['triangles'].values())
    stages=[]
    masks=[]
    hidden=[]
    for k,name in enumerate(NAMES):
        obj=f['objects'][name]
        q=('outside','boundary','inside').index(obj['frustum'])
        stages.append(q)
        h=int(obj['hiddenByWall'])
        hidden.append(h)
        indices=(1<<(2 if k==0 else 16))-1
        if row['stage']>=3:
            indices=sum(1<<j for j in obj['kept'])
            if row['stage']==4 and name=='middle':
                indices=0
        elif (row['stage']>=1 and not q) or (row['stage']>=2 and h):
            indices=0
        masks.append(indices)
    h=f['wallHeight']
    cam=f['camera']
    return dict(yaw=cam['yaw'],height=h,field=stages,hidden=hidden,masks=masks,
                counts=values,submitted=sum(n.bit_count() for n in masks),
                card=int(13<=row['view']<=15 and (row['angle']<90 or row['two'])),
                topY=model.project(cam,[0,h,5])[1] if cam['yaw']==0 else -1.,
                peakY=model.project(cam,[0,5,10])[1] if cam['yaw']==0 else -1.,
                through=sum(1 for p in model.scene(h)['middle']['vertices']
                            if model.at_wall(cam,p)[1]<=h))


def poses():
    out=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in (*TRANSITIONS,42,46):
            ticks.update((29,31))
        if i in (4,5,20,21,22,23,24,25,26,42,48,49,51):
            ticks.update((15,45))
        for j in {21:(7,),22:(36,),24:(45,76,83),25:(113,),49:(59,),51:(61,62,90,119)}.get(i,()):
            phases=[q for q in range(61) if pose(i,q)['clock']==j]
            if not phases:
                raise ValueError((i,j))
            ticks.add(phases[0])
        out.extend(pose(i,t) for t in sorted(ticks))
    return out
