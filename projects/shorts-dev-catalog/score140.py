"""140. Local speech phases select actual 60 Hz poses. All comparisons are synchronized."""
from functools import lru_cache
from math import sin,cos,radians
import climb140 as m

MODEL=m.report()
CUES=tuple((3*v,3*v+1,3*v+2) for v in range(1,18))
VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)
# First show the motion. Then inspect fixed contacts, isolates and two
# different interventions. k==204 and k==210 are deliberately distinct.
TIMES=(
    (120,156,204,246),
    (0,9,23,30),
    (30,30,31,66),
    (90,110,120,156),
    (180,180,190,204),
    (204,207,209,210),
    (210,215,233,246),
    (246,251,308,336),
    (204,207,209,210),
    (210,217,224,238),
    (238,253,282,330),
    (180,183,197,204),
    (204,206,209,210),
    (210,226,246,260),
    (270,278,300,336),
    (360,384,417,426),
    (450,474,480,540),
)
PIVOTS={
    3:(120,124,125,149),4:(180,203),5:(210,224,237),
    8:(24,29),11:(32,33,34,35,46,65),13:(114,119),14:(124,125,149,155),
    17:(203,),18:(205,206),19:(208,),21:(211,),22:(224,226,),23:(237,245),
    25:(270,294,300),26:(324,),30:(211,),31:(218,),34:(267,),35:(310,),
    38:(203,),42:(213,214,215,222,224),43:(234,244,245),44:(249,),
    46:(294,299),47:(325,),49:(389,390),50:(418,),53:(498,516,535)
}


def camera(v):
    """cx, cy, pixels per metre, yaw, pitch. Both axes retain their world sign."""
    if v==1:
        return (.94,1.91,249.,24.,24.)
    if v in (2,3):
        return (.65,1.30,251.,30.,6.)
    if v==4:
        return (.68,1.65,250.,24.,24.)
    if 9<=v<=14:
        return (.52,2.16,257.,18.,8.)
    if v==8 or v==15:
        return (.98,2.16,327.,24.,6.)
    if v in (16,17):
        return (1.25 if v==16 else 1.72,2.19,328.,24.,6.)
    return (.65,2.16,335.,24.,6.)


def clock(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a robot cue and integer review phase 0..60')
    a,b=TIMES[VIEWS[i]-1][i%3:i%3+2]
    t=min(54,max(0,tick-3))
    if b>a:
        for event in PIVOTS.get(i,()):
            if round((event-a)*54/(b-a))==t:
                return event
    return a+((b-a)*t+27)//54


def pose(i,tick):
    k=clock(i,tick)
    v=VIEWS[i]
    if 9<=v<=11:
        trials=[2,3]
    elif 12<=v<=14:
        trials=[0,0 if i==36 else 1]
    else:
        trials=[0]
    return dict(id=i,view=v,tick=tick,clock=k,trials=trials)


@lru_cache(None)
def state(trial,k):
    return m.frame(m.CASES[trial],k)


def project(row,j,point):
    cx,cy,scale,yaw,pitch=camera(row['view'])
    x,y,z=point
    a,b=radians(yaw),radians(pitch)
    u=(x-cx)*cos(a)+z*sin(a)
    depth=-(x-cx)*sin(a)+z*cos(a)
    v=(y-cy)*cos(b)-depth*sin(b)
    mid=540 if len(row['trials'])==1 else (278,802)[j]
    return mid+u*scale,540-v*scale


def poses():
    result=[]
    for i in VIEWS:
        ticks={0,30,60}
        for event in PIVOTS.get(i,()):
            t=min(range(61),key=lambda tick:abs(clock(i,tick)-event))
            assert clock(i,t)==event,(i,t,event)
            ticks.add(t)
        result.extend(pose(i,t) for t in sorted(ticks))
    return result
