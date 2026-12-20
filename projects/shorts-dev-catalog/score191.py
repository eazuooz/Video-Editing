"""Shared time and camera for two independent greenhouse setups at 60 Hz."""
from math import sin,cos,radians
import green191 as model


VIEWS={i:i//3 for i in range(3,57)}
# Each experiment is three cues wide. Only the inputs change across columns.
STAGES=(
    ('contact','',0,6,9,12),
    ('contact','chain',0,12,24,32),
    ('contact','',0,6,12,24),
    ('manual','',12,23,32,95),
    ('chain','metal',18,24,27,34),
    ('chain','wet',16,21,24,32),
    ('chain','',24,28,32,36),
    ('chain','',23,24,36,36),
    ('short','lamp',35,46,64,65),
    ('chain','',36,53,65,77),
    ('chain','',77,94,95,106),
    ('chain','empty',12,24,65,110),
    ('chain','manual',12,45,65,95),
    ('metal','metal_lamp',23,24,65,95),
    ('','',0,0,0,0),
    ('early','together',65,93,94,95),
    ('chain','',0,24,65,94),
    ('chain','',94,95,107,120),
)
EXTRA={
    8:(59,),14:(28,31,32,50,59),26:(1,),29:(29,30),31:(58,),33:(59,),34:(29,30),
    37:(59,),38:(39,40),41:(58,),44:(59,),46:(29,30),47:(29,30),
    49:(29,30),50:(29,30),53:(58,),54:(29,30),
}
KEYS=tuple((i,60) for i in VIEWS)+((4,30),(8,0),(10,30),(14,50),(23,30),(25,30),
    (29,29),(31,58),(33,59),(34,29),(38,40),(41,30),(46,30),(49,29),(50,29),(54,29))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a greenhouse cue and integer phase 0..60')
    v=VIEWS[i]
    stage=STAGES[v-1]
    a,b=stage[i%3+2:i%3+4]
    clock=(a*(60-tick)+b*tick+30)//60
    return dict(id=i,view=v,tick=tick,clock=clock,left=stage[0],right=stage[1])


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60,*EXTRA.get(i,())}
        a,b=pose(i,0)['clock'],pose(i,60)['clock']
        if b-a>=3 or i in (3,4,5,46,47):
            ticks.update((15,45))
        if b-a>=18 or i in (25,33,55):
            ticks.update((10,20,40,50))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


def lens(row,j):
    dual=bool(row['right'])
    yaw=-12+24*((row['id']-3)*60+row['tick'])/180 if row['view']==1 else 10
    return [282+516*j if dual else 540,776,.31 if dual else .35,yaw,8]


def project(cam,x,y,z=0):
    cx,cy,s,a,b=cam
    a,b=radians(a),radians(b)
    return [cx+s*(x*cos(a)-z*sin(a)),cy-s*(y*cos(b)+(x*sin(a)+z*cos(a))*sin(b))]


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Stale greenhouse pose')
    return [model.frame(case,row['clock']) for case in (row['left'],row['right']) if case]


def payload(row,first=False):
    inputs=[]
    for f in expected(row):
        setup=model.CASES[f['case']]
        inputs.append(dict(wood=setup.plate=='wood',source=setup.source,wet=setup.wet,
                           pulse=-1 if setup.pulse is None else setup.pulse,lamp=setup.lampTicks))
    return dict(pose=row,inputs=inputs)
