"""Presentation ticks for the 064 Unity comparison. Frame times below are illustrative."""
from math import cos, pi
from puddle064 import compare, frame_state, height

SCENES = [(3,6),(7,13),(16,21),(22,27),(30,36),(37,44),(45,48),(51,63),(66,69),(70,72)]
VIEWS = {i:scene for scene,(lo,hi) in enumerate(SCENES,1) for i in range(lo,hi+1)}
GAME = set(range(1,75))-set(VIEWS)
ENDS = {b for a,b in SCENES}
COST = compare()
FIRST, REPEAT = COST['first_use'], COST['repeat']
CLOCK = set()
TICKS = {i:64 for i in VIEWS}
for i in (4,6,18,23,25,27,31,35,39,43,52,54,56,59,60,62,63,69,71):
    TICKS[i] = 32


def span(i):
    return 0,TICKS[i]


def ease(t):
    u = max(0.,min(1.,t))
    return u*u*(3.-2.*u)


def lane(i,t):
    """Draw input at 0, transform inside the board at .5, reveal the leaf at 1."""
    at = lambda cue: ease(i-cue+t)
    if i<=13:
        # Preview the identical pictures, then trace each command back to its program.
        return {7:0.,8:ease(t),9:.25*ease(t),10:.25+.48*ease(t),
                11:.73,12:.21*ease(t),13:.21+.79*ease(t)}[i]
    if i<=36:
        return (at(32)+at(33))*.5 if i<=33 else .3*at(35)+.7*at(36)
    if i<=44:
        return .22*at(38)+.13*at(39)+.08*at(40)+.05*at(41)+.27*at(42)+.25*at(44)
    return at(46),at(48)


def pose(i,tick):
    if i not in TICKS or type(tick)!=int or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    u = tick/TICKS[i]
    t = ease(u)
    view = VIEWS[i]
    a = b = 0.
    if view in (2,5,6,7):
        steps = lane(i,u)
        a,b = steps if view==7 else (steps,steps)
    source = 60
    if view==1:
        # During the magnified comparison both ponds advance by the same input tick.
        source = {3:30+round(28*u),4:58+round(4*u),5:62+round(66*u),
                  6:59+round(2*u)}[i]
    elif view==8:
        if i<=52:source=52+round((i-51+u)*4)
        elif i<=56:source=60+round((i-53+u)*13)
        elif i<=60:source=58+round((i-57+u)*.5)
        elif i==61:source=60+round(t)
        else:source=61+round((i-62+u)*30)
    elif view==9:
        source=round(52+59*u) if i==66 else (111 if i==67 else round(52+(i-68+u)*34))
    elif view==10:
        source=round(52+6*t) if i==70 else (58 if i==71 else 58+round(56*u))
    first = frame_state(source,FIRST.missed)
    second = frame_state(source,REPEAT.missed)
    water = first if view==10 or (view==8 and i>=57) else second
    seconds = max(0.,water['seconds'])
    light = 1.
    wire = pins = 0.
    if view==3:
        seconds = {16:0.,17:0.,18:0.,19:.65*t,20:.65+.2*t,21:.85+.25*t}[i]
        wire=.76*(t if i==16 else 1.)
        pins=0. if i<17 else t if i==17 else 1.
    if view==4:
        seconds=.5
        light=cos(pi*(0 if i<=23 else t if i==24 else 1))
    # Two deadlines share one scale. First bar is the cached path.
    base = prep = drawn = 0.
    if view==8:
        base = REPEAT.frame_ms*(0 if i<55 else t if i==55 else 1.)
        prep = FIRST.preparation_ms*(0 if i<58 else t if i==58 else 1.)
        drawn = REPEAT.frame_ms*(0 if i<59 else t if i==59 else 1.)
    if view in (9,10):
        base=REPEAT.frame_ms
        prep=FIRST.preparation_ms
        drawn=REPEAT.frame_ms
    return dict(id=i,tick=tick,view=view,t=t,u=u,source=source,
                prior=first['visible'],cached=second['visible'],
                dropA=first['dropletY'],dropB=second['dropletY'],
                waterA=max(first['seconds'],0),waterB=max(second['seconds'],0),
                seconds=seconds,lilyY=height(1.09,.68,seconds),light=light,
                wire=wire,pins=pins,laneA=a,laneB=b,
                baseMs=base,prepMs=prep,drawMs=drawn,limitMs=FIRST.period_ms)


def testposes():
    for i,last in TICKS.items():
        marks=set(range(0,last+1,8))
        if i in (4,6,61):marks.update(range(0,last+1,4))
        for tick in sorted(marks):
            yield pose(i,tick)
