"""092. Index the baked volumes without a second simulation or time interpolation."""
from math import radians, sin, cos
from functools import lru_cache
import simmer092 as oven092

SCENES=[[2,2],[3,4],[5,6],[7,7],[8,8],[10,11],[12,12],[13,14],[15,16],[17,18],[19,19],[20,21],[22,22],[23,23],[24,24],[25,25],[26,26],[27,27],[28,28],[29,30],[31,32],[34,34],[35,36],[37,37],[38,39],[40,40],[41,41],[42,42],[43,43],[44,44],[45,45],[47,47],[48,49],[50,50],[51,51],[52,53],[54,54],[56,56],[57,57],[58,58],[59,59],[60,61],[62,62],[63,63],[64,64],[65,65],[66,67],[68,69],[70,70],[72,72],[73,73],[74,74]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(48 if v in (1,2,3,4,7,8,9,15,18,21,24,25,26,28,30,31,34,36,37,38,39,43,44,45,50,51,52) else 32)
       for i,v in VIEWS.items()}
# Key ranges in the field. A held value is for inspecting one instant from a new angle.
RANGES={
    'cross':{3:(17,49),4:(49,49),5:(49,49),26:(10,34),27:(34,42),28:(42,46),29:(46,51),
             30:(51,66),31:(66,97),50:(0,12),51:(12,53),52:(53,99)},
    'upright':{1:(0,40),2:(0,40)},
    'idle':{6:(40,80),7:(80,100),8:(100,100),9:(100,100),
            22:(15,23),23:(23,23),24:(23,23),25:(23,48),46:(50,92),47:(92,121)},
    'rise':{10:(14,14),11:(14,14),12:(41,41),13:(41,41),14:(0,5),15:(5,14),16:(14,17),
            17:(17,25),18:(25,47),19:(47,60),20:(60,65),21:(65,115)},
    'pot':{32:(9,18),33:(18,36),34:(36,59),48:(36,52),49:(52,80)},
    'steak':{35:(7,27),36:(27,55),37:(55,106)},
    'gust':{38:(4,52),39:(52,95),40:(6,22),41:(22,22),42:(22,22),43:(22,23),
            44:(23,56),45:(56,93)}
}
TAKE={v:key for key,spans in RANGES.items()for v in spans}
assert sorted(TAKE)==list(range(1,53))


@lru_cache(maxsize=1)
def fields():
    return oven092.open_report()['takes']


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span

def pose(i,tick):
    v=VIEWS[i]
    if type(tick)is not int or not 0<=tick<=TICKS[i]:raise ValueError('Outside motion')
    first,last=SCENES[v-1]
    t=(i-first+tick/TICKS[i])/(last-first+1)
    key=TAKE[v]
    a,b=RANGES[key][v]
    step=round(a+(b-a)*t)
    if v==2:step=round(t*72)%36
    row=fields()[key][step]
    shape=row['shape']
    cx,cy=row['cx'],row['cy']
    if v==2 and i==4:
        shape='ball'
        cx=21-42*tick/TICKS[i]
        cy=14.
    if abs(cx)>28:
        shape='none'
    angle=13*sin((step+25)*.024)
    span=96
    pitch=10
    if v in (2,3):angle=0
    if v in (4,5):
        angle=60*(t if v==4 else 1)
        span=96-14*t if v==4 else 82
    if 7<=v<=9:
        span=116
        pitch=12
        angle=0 if v==8 else 24*(t if v==9 else 1-t)
    if 10<=v<=13:
        angle=-8
        pitch=6
        span=78
    if 14<=v<=22:angle=0
    if 18<=v<=22:span=112
    if 22<=v<=25:angle=12
    if 26<=v<=31 or 50<=v<=52:angle=0
    if 32<=v<=37:
        span=89
        angle=-15+10*t
        pitch=7
    if 38<=v<=45 or v>=50:
        pitch=16
        span=104
    above=[pitch,angle,span,0,19 if 7<=v<=9 or 18<=v<=22 else 13,0]
    below=[0,0,76,0,15,0]
    if v==4:below=[8,angle,72,0,14,0]
    if 10<=v<=13:below=[14,19,72,0,15,0]
    if v in (38,39,43,44,45,50,51,52):
        below=[63,0,76,0,-2,-4]
    look=dict(id=i,view=v,tick=tick,t=round(t,6),step=step,kind=key,shape=shape,cx=cx,cy=cy,
              above=above,below=below,slot=row['frame'],light=row['lamp'][3],sample=row['sample'],lamp=row['lamp'],
              points=row['points'] if 40<=v<=42 else [],arrows=row['arrows'] if v in (12,17,18,19,21,27,28,33,34,36,44) else [])
    return look


def testposes():
    for i,last in TICKS.items():
        for t in (0,last//4,last//2,3*last//4,last):
            yield pose(i,t)


def markers(s,k):
    v=s['view']
    if k and (v in (38,39,43,44,45) or v>=50):
        return ((0,-1,0),(-14,-2,-8),(14,-2,-8))
    if 10<=v<=13 and k:
        return ((0,15,0),(-7,15,0),(7,15,0))
    if 32<=v<=37:
        return ((0,12,0),(-9,11,0),(9,11,0))
    if v in (2,3,4,5,26,27,28,29,30,31,51,52):
        return ((s['cx'] if s['shape']=='ball' else 0,14,0),(0,7,0),(0,22,0))
    return ((0,5,0),(-7,14,0),(7,14,0))
