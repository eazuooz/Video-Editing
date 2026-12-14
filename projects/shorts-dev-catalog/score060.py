"""A deterministic four-slot chest. The clock model is independent of the games."""
from streams060 import trace, step, PRIZES
from math import floor

SCENES = [range(a, b+1) for a, b in
          ((3,7),(10,16),(17,22),(25,30),(31,37),(40,45),(46,50),(53,58),(59,63))]
VIEWS = {i:v for v,scene in enumerate(SCENES,1) for i in scene}
GAME = set(range(1,66))-set(VIEWS)
ENDS = {scene[-1] for scene in SCENES}
TICKS = {i:48 for i in VIEWS}
TICKS.update({3:76,6:58,13:62,14:76,16:60,20:52,22:88,26:62,28:64,
              30:66,33:84,35:58,37:76,43:65,45:76,50:62,54:77,58:53,61:76})
CLOCK = set()


def span(i):
    return 0,TICKS[i]


def pose(i,tick):
    view=VIEWS[i]
    if type(tick)!=int or not 0<=tick<=TICKS[i]:
        raise ValueError(tick)
    t=tick/TICKS[i]
    u=t*t*(3-2*t)
    seed=2 if view==4 and (i>28 or i==28 and u>=.7) else 1
    swap=view==8 and (i>54 or i==54 and tick==TICKS[i])
    slots=('crown','gem','pearl','apple') if swap else PRIZES
    extra=view in (6,7,9)
    split=view==7
    order=['chest','sparkle','chest'] if extra else ['chest','chest']
    top=trace(1,['chest']*4)
    other=trace(seed,order,split=split,prizes=slots)
    row=[d.after for d in top]
    lower=[d.after for d in other]
    # Numbered markers represent actual requests. A decorative draw never awards treasure.
    receiver=0
    if view==3:
        receiver=1 if i<=18 else 2 if i<=20 else min(2,floor(u*3)) if i==22 else 0
    if view==4:receiver=int(i==30)
    if view in (6,7):
        steps=(42,43,45) if view==6 else (47,48,50)
        receiver=sum(k<i or k==i and u>=.45 for k in steps)
    if view==8:receiver=2 if i>=55 else 0
    if view==9:
        receiver=1 if i<=60 else min(3,1+floor(u*3)) if i==61 else 3
    value=lower[receiver-1] if receiver else 0
    gift=other[receiver-1].prize if receiver else None
    prize=0 if not gift or gift=='sparkle' else PRIZES.index(gift)+1
    counters=0
    if view==2:
        counters={10:1,11:1,12:1+int(u>=.4),13:2,14:2+int(u>=.5)*2,
                  15:4+min(4,floor(u*5)),16:8-min(5,floor(u*6))}[i]
    return dict(id=i,view=view,tick=tick,t=t,u=u,seed=seed,high=row,low=lower,
                cursor=receiver,slot=value,prize=prize,split=int(split),
                swap=int(swap),counters=counters)


def testposes():
    for i,d in TICKS.items():
        ticks={0,d//4,d//2,3*d//4,d}
        if i in (3,6,12,14,15,16,18,20,22,26,28,30,33,35,37,43,45,48,50,54,56,61):
            ticks.update(range(0,d,4))
        for tick in sorted(ticks):
            yield pose(i,tick)
