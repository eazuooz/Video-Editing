"""Silent striping rig. Time advances at 60 Hz. Each dialogue phase spans 0..60."""
from functools import lru_cache
import paint145 as model


SCENES={
    1:('plain', (0,0,0,0)),
    2:('plain', (0,0,0,0)),
    3:('nozzle',(0,0,30,30)),
    4:('cover', (0,15,30,60)),
    5:('cover', (60,89,90,120)),
    6:('cover', (120,120,120,120)),
    7:('cover', (120,120,120,120)),
    8:('height',(0,0,0,0)),
    9:('height',(0,60,60,60)),
    10:('bright',(60,60,60,60)),
    11:('nozzle',(0,0,15,30)),
    12:('work',(0,0,10,30)),
    13:('work',(30,30,60,90)),
    14:('work',(90,150,210,240)),
    15:('work',(240,240,270,270)),
    16:('work',(270,270,300,300)),
    17:('work',(300,300,300,300)),
    18:('work',(150,240,270,300)),
}
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
CASES=tuple(model.CASES)
COLOURS=tuple(model.COLORS.values())


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected demo cue and phase 0..60')
    v=VIEWS[i]
    case,stops=SCENES[v]
    a,b=stops[i%3:i%3+2]
    clock=a+((b-a)*min(50,max(0,tick-5))+25)//50
    if i in (30,31):
        case='height'
    if i in (52,53):
        case='work-shadow'
    angle=(v in (1,7,8,12,13,14,16,18) or i in (27,28))
    scale,cx=300,0.
    if 4<=v<=7:
        scale,cx=200,-.75
    if v in (12,13,14,18):
        scale,cx=200,.15
    if v in (15,16,17):
        scale,cx=300,.9
    return dict(id=i,view=v,tick=tick,clock=clock,trial=CASES.index(case),
                angle=int(angle),scale=scale,cx=cx,reverse=int(i==8))


def name(row):
    return CASES[row['trial']]


def camera(row):
    return 'angle' if row['angle'] else 'top'


@lru_cache(1024)
def _frame(case,clock):
    return model.frame(case,clock)


def frame(row):
    return _frame(name(row),row['clock'])


def project(row,x,y,z):
    co=model.VIEWS[camera(row)]
    return (540+(x-row['cx'])*row['scale'],
            540-(float(co[0])*z+float(co[1])*y)*row['scale'])


def bounds(row):
    # Left, upper, right, lower PNG edges of the top and the near side.
    result={}
    f=frame(row)
    for j,box in enumerate(f['boxes']):
        x0,y0,z0=box['minXYZ']
        x1,y1,z1=box['maxXYZ']
        l,t=project(row,x0,y1,z1)
        r,b=project(row,x1,y0,z0)
        seam=project(row,x0,y1,z0)[1]
        result[8+2*j]=(l,t,r,seam)
        if row['angle']:
            result[9+2*j]=(l,seam,r,b)
    return result


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Changed case, viewpoint, or clock')
    f=frame(row)
    return dict(x=f['x'],vx=f['vx'],height=f['height'],reach=f['extension'],
                patch=f['patch'] or [],tip=f['nozzleXYZ'] or [],spray=int(f['spray']),
                shade=[v for r in f['shadowRects'] for v in r],
                paleBody=int(f['boxes'][0]['top']=='bright'),
                paleTip=int(len(f['boxes'])==2 and f['boxes'][1]['top']=='bright'),
                front=-1 if row['reverse'] else 1)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in (10,13,14,15,17,27,34,35,37,38,40,41,42,43,44,46,49,54,55,56):
            ticks.update((16,44))
        if i in (10,15,16,27,40,41,46,49):
            ticks.update((9,53))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows
