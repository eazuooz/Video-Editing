"""Choose what persists in a paper checkpoint and animate the transfer."""
from math import floor
from islands059 import Trip, note, resume

SCENES = [range(a,b+1) for a,b in
          ((3,8),(11,16),(19,25),(26,32),(35,40),(41,45),(46,49),(52,57),(58,62))]
VIEWS = {i:v for v,scene in enumerate(SCENES,1) for i in scene}
GAME = set(range(1,65))-set(VIEWS)
ENDS = {scene[-1] for scene in SCENES}
TICKS = {i:48 for i in VIEWS}
TICKS.update({3:54,8:60,14:54,20:66,21:72,29:66,30:60,38:90,40:62,46:72,52:78,55:66,58:72,60:66})
CLOCK = set()
START = Trip(2,5,'mine',3)
FIRST = note(START,1)
NEXT = note(START,2)
COPY = FIRST[0]+'6'+FIRST[2:]
SWAP = FIRST[1]+FIRST[0]+FIRST[2:]
TEN = note(Trip(2,7,'mine',0),1)


def span(i):
    return 0,TICKS[i]


def pose(i,tick):
    view=VIEWS[i]
    if not 0<=tick<=TICKS[i] or type(tick)!=int:
        raise ValueError(tick)
    t=tick/TICKS[i]
    u=t*t*(3-2*t)
    slip=FIRST
    if i==40:slip=TEN
    if view==6:slip=NEXT
    if view==7 and (i>46 or t>=.5):slip=COPY
    if view==8 and (i>52 or t==1):slip=SWAP
    try:
        trip=resume(slip)
    except ValueError:
        assert view==7 and slip==COPY
        trip=None
    digits=list(map(int,slip))
    total=sum(digits[:3])
    count=4
    apples=ore=island=0
    if view==3:
        island=START.island
        ore=0 if i<20 else floor(u*START.ore) if i==20 else START.ore
        apples=0 if i<21 else floor(u*START.apples) if i==21 else START.apples
        count=0 if i<=22 else int(i>23 or u>=.62)+int(i>24 or i==24 and u>=.62)
    if view==4:
        count=2
        island=0 if i==26 else trip.island
        apples=0 if i<30 else floor(u*trip.apples) if i==30 else trip.apples
    if view==5:
        count=2 if i==35 or i==36 and t<.5 else 3 if i<39 or i==39 and t<.45 else 4
    if view==6:
        count=2 if i==41 and u<.4 else 3 if i==41 or i==42 and u<.4 else 4
        if i>=44:island,apples=trip.island,trip.apples
    if view==8 and i>=55:
        island=trip.island
        apples=0 if i==55 else floor(u*trip.apples) if i==56 else trip.apples
    if view==9 and i>=60:
        island,apples=trip.island,floor(u*trip.apples) if i==60 else trip.apples
    if view<=2:count=0
    return dict(id=i,view=view,tick=tick,t=t,u=u,first=list(map(int,FIRST)),
                digits=digits,count=count,total=total,valid=int(trip is not None),
                apples=apples,ore=ore,island=island)


def testposes():
    for i,d in TICKS.items():
        ticks={0,d//4,d//2,3*d//4,d}
        if i in (3,8,14,20,21,23,24,29,30,36,38,39,40,41,42,46,52,55,56,58,60,62):
            ticks.update(range(0,d,3))
        for tick in sorted(ticks):
            yield pose(i,tick)
