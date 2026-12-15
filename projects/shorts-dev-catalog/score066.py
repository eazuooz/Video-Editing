"""The hand raising the bun and the silhouette on the wall have separate clocks."""
from bakery066 import bun, screen, wall_point, FOV

SCENES = [(3,5),(8,12),(13,16),(19,22),(23,27),(28,31),
          (34,41),(42,48),(51,55),(56,59),(62,67)]
VIEWS = {i:s for s,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
GAME = set(range(1,68))-set(VIEWS)
MOVING = {3,8,9,10,11,13,14,15,19,20,21,22,23,24,25,26,28,34,35,37,38,42,44,47,51,53,56,58,62,63,64,66,67}
TICKS = {i:60 if i in MOVING else 30 for i in VIEWS}
ENDS = {b for a,b in SCENES}


def span(i):
    return 0,TICKS[i]


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def pose(i,tick):
    if i not in VIEWS or type(tick)!=int or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    t=tick/TICKS[i]
    v=VIEWS[i]
    def ramp(a,b=None):
        return min(1.,max(0.,(i-a+t)/((b or a)-a+1)))

    hand=body=pull=0.
    fov=FOV
    camera='eye'
    arm=True
    secondShadow=False
    bodyInView=False
    if v==1:
        hand=ramp(3)
    elif v==2:
        hand=body=ramp(8,9)
        pull=.55*(1-ease(ramp(10)))+ease(ramp(11))
    elif v==3:
        camera='counter'
        hand=body=1.
        pull=ease(ramp(13,14))
    elif v==4:
        camera='studio'
        hand=body=ramp(22)
    elif v==5:
        body=ramp(23,24)-ramp(25)
        hand=body+ramp(26)
    elif v==6:
        hand=1.
        fov=55.
    elif v==7:
        hand=body=1.
        fov=55.+35.*ease(ramp(37,38))
    elif v==8:
        camera='side' if i<=45 else 'eye'
        hand=1.
        body=.4*(1-ramp(44))
        secondShadow=i in (47,48)
    elif v==9:
        hand=1.
        bodyInView=i<53 or (i==53 and t<.5)
    elif v==10:
        hand=1.
        camera='counter'
        arm=False
    elif v==11:
        hand=body=ramp(63,64)
        fov=90.
        camera='counter' if i==66 else 'eye'
    def centre(lift):
        x,y,z=bun(lift)
        return [x-.112*pull,y,z-.255*pull]
    near,far=centre(hand),centre(body)
    def coords(p,angle):
        return list(screen(p,angle))

    return dict(id=i,view=v,tick=tick,progress=t,hand=near,body=far,fov=fov,
                camera=camera,arm=arm,extra=secondShadow,overlap=bodyInView,
                wall=list(wall_point(far)),eyeXY=coords(near,fov),
                shadowXY=coords(wall_point(far),FOV),
                customerXY=coords([-far[0],far[1],1.8-far[2]],FOV))


def testposes():
    for i,end in TICKS.items():
        samples=set(range(0,end+1,10))
        if i in (3,11,14,22,26,37,38,47,53,64):
            samples.update(range(0,end+1,5))
            samples.update([end//2-1,end-1])
        for t in sorted(samples):
            yield pose(i,t)
