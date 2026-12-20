"""Ordered views of a courier on a one-sided card. Source ticks run at 60 Hz."""
from functools import lru_cache
from math import floor
import turn181 as model


VIEWS={i:i//3 for i in range(3,57)}
TIMES=(
    ('turn',0,9,19,28),                  # D1, the village turns
    ('fixed',0,0,0,0),
    ('fixed',0,30,59,60),
    ('fixed',60,95,120,120),
    ('billboard',0,30,60,90),
    ('billboard',90,120,180,240),
    ('turn',0,60,120,180),
    ('turn',0,29,30,120),
    ('dolly',0,120,240,240),
    ('ahead',0,20,40,60),
    ('overlay',60,75,120,120),
    ('behind',120,120,120,180),
    ('behind',0,75,75,75),
    ('ahead',0,75,120,240),
    ('orbit',0,15,60,120),
    ('turn',120,150,180,210),
    ('turn',210,240,240,240),
    ('orbit',120,60,15,0),
)
FACES=('front','left','back','right')
ATLAS=tuple(''.join(model.frame('turn',t)['rows']) for t in (0,60,120,180))
KEYS=tuple((i,60) for i in VIEWS)+((9,0),(11,0),(15,0),(21,0),(25,0),(27,0),
                                  (30,15),(32,15),(34,0),(38,30),(42,0),(43,0),
                                  (45,0),(46,15),(54,0),(56,30))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a card cue and an integer phase 0..60')
    v=VIEWS[i]
    section=TIMES[v-1]
    k=1+i%3
    t=(section[k]*(60-tick)+section[k+1]*tick+30)//60
    return dict(id=i,view=v,tick=tick,kind=section[0],clock=t)


def poses():
    rows=[]
    for i in VIEWS:
        a,b=pose(i,0)['clock'],pose(i,60)['clock']
        ticks={0,30,60}
        if abs(a-b)>=2:
            ticks.update((15,45))
        if i in (10,16,21,22,23,26,27,28,30,31,32,34,38,39,42,43,44,45,46,47,54,55,56):
            ticks.update((10,50))
        if i in (11,25):
            ticks.update((29,31))
        for t in range(61):
            if b-a>=3 and VIEWS[i] in (7,8,15,16,17) and pose(i,t)['clock'] in (29,30,89,90,149,150,209,210):
                if t==0 or pose(i,t-1)['clock']!=pose(i,t)['clock']:
                    ticks.add(t)
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


@lru_cache(None)
def scene(kind,t):
    return model.frame(kind,t)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown village pose')
    return scene(row['kind'],row['clock'])


def payload(row,first=False):
    f=expected(row)
    data=dict(pose=row,drawing=''.join(f['rows']))
    if first:
        data.update(atlas=list(ATLAS),colours=list(model.PALETTE))
    return data


def raster(f):
    """Nearest PNG pixel for each nonempty cell. A separate check counts the exact centre rays."""
    if not f['front'] or f['width']<45:
        return []
    cam,anchor=f['camera'],f['anchor']
    result=[]
    for j,line in enumerate(f['rows']):
        for i,digit in enumerate(line):
            if digit=='.':
                continue
            tag=1+int(digit)
            if f['depthTest'] and f['pillar']:
                p=model.world(anchor,f['right'],i+.5,j+.5)
                x,y,_=model.project(cam,p)
                u=(floor(x)+.5-540)/model.FOCAL
                v=(540-floor(y)-.5)/model.FOCAL
                direction=[a+b*u+c*v for a,b,c in zip(cam['forward'],cam['right'],cam['up'])]
                n=f['normal']
                den=sum(a*b for a,b in zip(n,direction))
                t=sum(a*(b-c) for a,b,c in zip(n,anchor,cam['eye']))/den
                target=[a+b*t for a,b in zip(cam['eye'],direction)]
                if model.blocked(cam['eye'],target,f['pillar']):
                    tag=11
            result.append(tag)
    return result
