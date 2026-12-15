"""One planar contact study. Every step refers to a physical centre, never to gameplay code."""
from functools import lru_cache
from math import ceil, floor, hypot, log
from balls070 import Disc, address, displaced, lit, room, separate, touch

SCENES=[(3,9),(12,16),(17,21),(22,25),(28,34),(35,39),(40,45),
        (48,52),(53,56),(59,62),(63,66),(69,73),(74,76),(77,80)]
VIEWS={i:j for j,(lo,hi) in enumerate(SCENES,1) for i in range(lo,hi+1)}
ENDS={hi for lo,hi in SCENES}
MOVING={3,4,5,7,8,12,15,16,18,19,22,23,25,29,30,32,33,34,35,36,37,38,
        40,41,42,43,44,45,48,49,51,53,54,55,56,59,60,61,62,64,65,66,69,71,72,74,77,78,79,80}
TICKS={i:60 if i in MOVING else 30 for i in VIEWS}
W=.5
R=.25
SPARSE=room()
DENSE=room(256,.18)
# Stable colours on the upper face of a centre marker.
BASE,LEAD,NEAR,HIT,MISS=range(5)


def ease(f):
    x=max(0.,min(1.,f))
    return x*x*(3.-2.*x)


def physical(x,z,r=R):
    return Disc(x,z,r)


def push(dt):
    # With this drag a speed of 2*ln(2) m/s covers exactly 1 m in the first second.
    return displaced(dt,2*log(2),log(2))


@lru_cache(None)
def pose(i,tick):
    limit=TICKS[i]
    if not 0<=tick<=limit:raise ValueError('frame out of range')
    u=tick/limit
    def at(j):return 1. if i>j else 0. if i<j else u
    def f(j):return ease(at(j))
    v=VIEWS[i]
    grid=reach=0
    scale,pitch=278.,76.
    targetX=targetZ=targetY=0.
    robot=None
    head=0.
    objects=[]
    ring=0.
    shape=''
    probes=[]
    lines=[]
    checks=[]
    timer=0.
    distance=0.
    speed=0.
    selected=-1
    def add(d,kind=BASE,y=None,angle=0.):
        objects.append([d.x,d.r if y is None else y,d.z,d.r,kind,angle])
    def segment(a,b,kind=NEAR):
        lines.extend([*a,*b,kind])
    if v==1:
        scale=59.+(194.-59.)*f(5)*(1-f(8))
        pitch=49+21*f(3)
        if i in (3,4,9) or i==8 and u>=.99:
            for k,d in enumerate(SPARSE):
                add(d,LEAD if i>=8 and k==0 else BASE)
            if i<5:
                robot=physical(-5.9+.45*f(4),-2.9)
        else:
            four=[physical(-1.52,.54),physical(-.56,-.75),physical(.63,.85),physical(1.52,-.47)]
            for j,d in enumerate(four):add(d,LEAD if j in (0,3) else BASE)
            for a,b in [(0,3),(0,1),(0,2),(1,2),(1,3),(2,3)][:1+floor(5*at(7))]:
                segment((four[a].x,four[a].z),(four[b].x,four[b].z))
    elif v==2:
        grid=1
        targetZ=.25
        robot=physical(-.75+W*f(12),.25)
        reach=1 if i>=13 else 0
        a=physical(.12+.13*f(15),.25)
        for d in [a,physical(.32,.83),physical(-.85,-.31),physical(1.13,-.54),physical(-1.14,.84)]:
            x,z=address(robot,W)
            dx,dz=address(d,W)
            near=max(abs(dx-x),abs(dz-z))<=1
            add(d,HIT if i>=14 and touch(robot,d) else NEAR if i==13 and near else BASE)
        distance=max(0.,R*2-(a.x-robot.x))
        selected=0 if i>=14 else -1
        head=f(16)*30
    elif v==3:
        grid=int(i>=18)
        pitch=61+28*f(18)
        selected=0 if i>=19 else -1
        for j,(x,z) in enumerate([(.42,.36),(-.65,.65),(-.37,-.48),(1.18,-.52)]):
            add(physical(x,z),LEAD if j==0 else BASE)
    elif v==4:
        grid=1
        pitch=89.
        scale=283+343*f(22)
        delta=.226-.082*f(23)
        for j,d in enumerate([physical(-delta,-delta),physical(delta,delta)]):
            add(d,LEAD if j==0 else HIT if i==25 else MISS if i>=23 else BASE)
        selected=0
        reach=int(i==25)
        distance=hypot(2*delta,2*delta)
    elif v==5:
        pitch=89.
        scale=220.
        targetX,targetZ=-.25,.25
        grid=int(i>=29)
        selected=0
        a,b=physical(-.06,.25),physical(.58,.25,R+.18*f(32))
        reach=2 if i==34 else int(i>=30)
        add(a,LEAD)
        add(b,HIT if i==34 else MISS if touch(a,b) else BASE)
        add(physical(-.57,.48),NEAR if i>=30 else BASE)
        add(physical(-.32,-.34),NEAR if i>=30 else BASE)
        distance=b.x-a.x
    elif v==6:
        scale,pitch=247.,89.
        grid=1
        selected=0 if i>=36 else -1
        for j,d in enumerate([physical(-.73+f(37),.26),physical(.42,.39),physical(-1.21,-.62),physical(.71,-.21)]):
            add(d,LEAD if j==0 else NEAR if i>=38 and j==1 else BASE)
    elif v==7:
        pitch=89.
        scale=484.
        targetZ=.25
        grid=int(i<=40)
        distance=.64+.14*f(43)-.28*f(44)-.1*f(45)
        for j,x in enumerate((-.5*distance,.5*distance)):
            add(physical(x,.25),HIT if distance<=.5000001 else LEAD if not j else NEAR)
        if i>=41:
            left=-distance/2
            segment((left,.25),(left+R*f(41),.25),LEAD)
            if i>=42:segment((left+R,.25),(left+R+R*f(42),.25),NEAR)
    elif v==8:
        scale,pitch=236.,88.
        robot=physical(0,0)
        ring=1.18*f(48)
        shape='circle' if i<51 else 'fan'
        for x,z in [(-.62,.12),(.73,.12),(.76,.76),(.29,-.85),(1.52,-.04),(-.36,.88)]:
            on=lit(x,z,ring,shape)
            add(physical(x,z,.155),HIT if on and i>48 else MISS if i>=51 and x<0 else BASE)
    elif v==9:
        scale,pitch=272.,89.
        robot=physical(-1.2,0)
        shape='strip'
        ring=1.82*f(53)
        for j,(dx,z) in enumerate([(.65,.16),(1.31,-.44),(2.03,.05),(2.6,.16)]):
            x=robot.x+dx
            correct=lit(dx,z,ring,'strip')
            wrong=i==56 and .04<u<.68
            add(physical(x,z,.137),HIT if correct else MISS if wrong and j==3 else BASE)
            if i>=54 and j==(0 if i==54 else 3):
                segment((x,z),(x if wrong else min(x,robot.x+ring),0),MISS if wrong else NEAR)
    elif v==10:
        scale,pitch=271.,55.
        timer=at(60)+at(61)+at(62)
        distance,speed=push(timer)
        robot=physical(-1.52+.16*f(59),0)
        add(physical(-.86+distance,0),LEAD,angle=-distance/R)
        for t in range(floor(timer)+1):probes.extend([-.86+push(t)[0],0])
    elif v==11:
        scale=597.
        pitch=89.
        a,b=physical(-.2,0),physical(.2,0)
        left,right=separate(a,b)
        for d,k in zip([a,b],[left,right]):
            add(physical(d.x+(k.x-d.x)*f(66),0),HIT if f(66)==1 else LEAD if d==a else NEAR)
            if i>=65:segment((d.x,0),(k.x,0),NEAR)
        distance=.1*(1-f(66))
    elif v in (12,13):
        scale=63.
        pitch=76+13*f(69)
        compact=f(74)
        for k,(d,e) in enumerate(zip(SPARSE,DENSE,strict=True)):
            x=d.x*(1-compact)+e.x*compact
            z=d.z*(1-compact)+e.z*compact
            add(physical(x,z),LEAD if k==0 else BASE)
        grid=int(71<=i<=73 or i==76)
        if i in (71,72,73):selected=0;reach=1
    elif v==14:
        scale=340.
        targetY=.94*f(78)
        pitch=86-70*f(78)
        a,b=physical(-.67,0),physical(.37,0)
        add(a,BASE)
        add(b,LEAD)
        # The last ball drops vertically onto the ball under it. A floor-only test
        # still sees the same centre while the actual 3D separation is changing.
        t=at(79)*.48+at(80)*.6
        high=1.62-.5*9.81*min(t,(2*.87/9.81)**.5)**2
        impact=(2*.87/9.81)**.5
        if t>impact:
            dt=t-impact
            up=1.72
            high=.75+max(0.,up*dt-.5*9.81*dt*dt)
        add(b,HIT if abs(high-.75)<1e-5 else MISS,high)
        distance=high-R
    else:raise AssertionError(v)
    # Interleaved arrays round-trip through Unity JsonUtility.
    if robot is not None:checks=[robot.x,robot.z,robot.r,head]
    return dict(id=i,view=v,tick=tick,progress=u,scale=scale,pitch=pitch,targetX=targetX,targetZ=targetZ,targetY=targetY,
                balls=[n for o in objects for n in o],robot=checks,lines=lines,trail=probes,grid=grid,
                selected=selected,reach=reach,shape=shape,ring=ring,timer=timer,speed=speed,distance=distance)


def testposes():
    for i,total in TICKS.items():
        tests=set(range(0,total+1,10))|{total//2}
        if i in (7,15,23,32,37,44,51,55,56,60,66,74,79,80):
            tests.update(range(0,total+1,4))
        for k in sorted(tests):yield pose(i,k)
