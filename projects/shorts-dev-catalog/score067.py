"""Two simultaneous views of a single path. Ticks are simulation indices."""
from garden067 import Camera, floor, fly, CLEARANCE
from math import dist

SCENES=[(3,5),(8,13),(14,17),(20,24),(25,30),(33,37),
        (38,43),(46,49),(50,52),(53,56),(59,62),(63,67)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
MOVING={3,4,5,8,9,10,11,12,14,15,16,17,21,22,23,24,26,27,29,30,34,35,
        36,37,38,39,40,41,42,43,46,47,48,50,51,52,54,55,59,60,61,62,64,65,66,67}
TICKS={i:60 if i in MOVING else 30 for i in VIEWS}

def span(i):
    return 0,TICKS[i]

def smooth(x):
    return x*x*(3-2*x)

def pose(i,tick):
    if type(tick)!=int or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    v=VIEWS[i]
    t=tick/TICKS[i]
    def ramp(a,b=None):
        return max(0.,min(1.,(i-a+t)/((b or a)-a+1)))
    key='ramp'
    mode='level'
    guide='none'
    click=8.
    yaw=-24.
    pitch=36.
    x=0.
    guideEnd=8.
    alternate=False
    ray=0.
    if v==1:
        x=4.6*ramp(4,5)
    elif v==2:
        pitch=65.-29.*smooth(ramp(8))
        click=4.+4.*smooth(ramp(9))
        ray=ramp(10,11)
        guide='ground'
        guideEnd=8*ramp(12)
    elif v==3:
        key='ramp' if i<=15 else 'descent'
        x=4.2*ramp(14,15) if i<=15 else 8*ramp(16,17)
        guide='level'
    elif v==4:
        mode=guide='cursor'
        guideEnd=8*ramp(23)
        x=8*ramp(24)
    elif v==5:
        mode=guide='cursor'
        click=8-6*smooth(ramp(27))+6*smooth(ramp(30))
        x=4.2*ramp(29) if i<30 else 8*ramp(30)
        alternate=i==30
    elif v==6:
        mode=guide='cursor'
        alternate=True
        key='constant' if i>=36 else 'ramp'
        click=2+6*smooth(ramp(34,35) if i<36 else ramp(36,37))
    elif v==7:
        mode=guide='follow'
        key='descent' if i==41 else 'ramp'
        click=2.+6*smooth(ramp(42))
        x=8*ramp(40) if i<=40 else 8*ramp(41) if i==41 else 8*ramp(43)
    elif v==8:
        key='step'
        mode=guide='follow'
        x=2.8+1.15*ramp(47)+2.3*ramp(48)
    elif v==9:
        key='step'
        mode='follow'
        guide='level'
        guideEnd=8*ramp(51)
        x=6.5*ramp(52)
    elif v==10:
        key='step'
        mode='follow'
        guide='level'
        x=6.5
        pitch=36.+54.*(smooth(ramp(54))-smooth(ramp(55)))
    elif v==11:
        key='step'
        mode=guide='follow'
        guideEnd=8*ramp(59)
        x=6.5 if i==59 else 8*ramp(60,61)
        yaw=-24.-9.*smooth(ramp(62))
    elif v==12:
        key='step'
        mode='follow'
        guide='split'
        guideEnd=8*ramp(64)
        pitch=90.
        yaw=0.
        x=3.95*ramp(65)+4.05*ramp(66,67)
    pick=(click,floor(key,click),0.)
    eye=Camera(yaw,pitch)
    hit=eye.pick(key,eye.plane(pick))
    assert hit and dist(hit,pick)<1.e-5,(i,tick,pick,hit)
    return dict(id=i,tick=tick,view=v,progress=t,terrain=key,method=mode,
                guide=guide,guideEnd=guideEnd,compare=alternate,ray=ray,
                yaw=yaw,pitch=pitch,click=click,point=list(pick),
                firefly=list(fly(key,mode,x,click)),ground=floor(key,x),
                flower=floor(key,8.)+CLEARANCE)

def testposes():
    for i,last in TICKS.items():
        ticks=set(range(0,last+1,10))|{last//2}
        if i in (4,5,15,29,47,48,52,54,55,60,61,66):
            ticks.update(range(0,last,4))
        for k in sorted(ticks):
            yield pose(i,k)
