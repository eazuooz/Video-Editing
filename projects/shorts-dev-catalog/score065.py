"""Animation samples for the ladder study. All distances in metres."""
from climb065 import stand, rotate_demo, solve_demo, slide, smooth, GRIP, PALM

SCENES = [(3,5),(8,12),(13,16),(19,23),(24,28),(31,36),
          (37,43),(44,49),(52,59),(60,63),(66,69)]
VIEWS = {i:s for s,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
GAME = set(range(1,70))-set(VIEWS)
ENDS = {b for a,b in SCENES}
TICKS = {i:60 for i in VIEWS}
for i in (4,5,9,11,15,22,23,27,28,32,33,34,35,36,38,39,40,41,43,
          46,47,48,49,53,54,55,56,58,59,61,63):
    TICKS[i]=30
CLOCK={52,57}


def span(i):
    return 0,TICKS[i]


def before(i,t,begin,end):
    return min(1.,max(0.,(i-begin+t)/(end-begin+1)))


def pose(i,tick):
    if i not in VIEWS or type(tick)!=int or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    t=tick/TICKS[i]
    view=VIEWS[i]
    other=None
    appearance=0
    if view==1:
        p=before(i,t,3,3)
        main=stand(p,.30)
        other=stand(p,.34,mode='none')
    elif view==2:
        # Keep the original contact until the shot names the distance.
        p=before(i,t,10,10)
        main=stand(p,.30)
    elif view==3:
        appearance=1 if i==13 else 2
        main=stand(t if i==16 else 1.,.30)
    elif view==4:
        gap=.30+.04*smooth(before(i,t,20,20))
        main=stand(before(i,t,21,21),gap,mode='none')
    elif view==5:
        pivot=smooth(before(i,t,25,25))
        gap=max(.30,.34-.04*smooth(before(i,t,24,24))) if i==24 else .30
        p=1.-smooth(t) if i==24 else before(i,t,26,26)
        other=stand(p,gap,1.,'none')
        main=stand(p,gap,1.-.12*pivot,'none')
    elif view==6:
        main=stand(before(i,t,31,31),mode='none')
    elif view==7:
        if i<=41:
            main=rotate_demo(t if i==37 else 1.)
        else:
            main=solve_demo(t if i==42 else 1.)
    elif view==8:
        main=stand(1.)
    elif view==9:
        # Separate a continuous demonstration from the two stills showing
        # the penultimate and final state. Keep the second hand above its own rung.
        if i==52:
            left,right=t,0.
        elif i==53:
            left,right=59/60,0.
        elif i<=56:
            left,right=1.,0.
        else:
            left,right=1.,before(i,t,57,57)
        main=stand(left,mode='snap')
        other=stand(right,mode='blend')
    elif view==10:
        scale=1.-.24*smooth(before(i,t,60,60))
        lift=.11*smooth(before(i,t,62,62))
        main=stand(1.,size=scale,body=lift,short=True)
    else:
        main=slide(i-66+t)
    return dict(id=i,tick=tick,view=view,progress=t,material=appearance,
                actor=main,paired=other is not None,second=other or main)


def testposes():
    for i,last in TICKS.items():
        steps=set(range(0,last+1,10))
        if i in (3,10,19,20,21,26,37,42,52,57,60,62,66,67,68,69):
            steps.update(range(0,last+1,5))
            steps.add(last-1)
        for tick in sorted(steps):
            yield pose(i,tick)
