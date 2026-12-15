"""063. Reproducible point construction, easing and independent roof profile."""
from bezier063 import clock,net
from math import atan2,degrees,dist

SCENES=[(3,8),(11,18),(19,22),(23,29),(32,40),(41,45),(48,55),(58,61),(62,67),(68,77)]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
GAME=set(range(1,80))-set(VIEWS)
CLOCK={72,73,74,75,76,77}
DYNAMIC={3,4,5,6,8,11,13,14,15,16,19,20,21,23,24,25,26,27,28,29,32,33,34,35,36,37,38,39,
         41,42,44,45,48,50,51,52,53,54,55,59,60,61,62,63,64,65,66,67,69,70,71,72,75,76}
TICKS={i:64 if i in DYNAMIC else 32 for i in VIEWS}
TIP=((0.,0.),(4.,8.),(8.,0.))
CROSS=((0.,4.),(2.,8.),(6.,0.),(8.,4.))


def span(i):
    return 0,TICKS[i]


def ease(u):
    t=max(0.,min(1.,u))
    return t*t*(3.-2.*t)


def controls(i,u):
    if i<=18:
        return (0.,0.),(8.,0.)
    if i<=45:
        y=8.+2.*ease(i-41+u)-10.*ease(i-45+u)
        return TIP[0],(4.,y),TIP[-1]
    shift=ease(i-59+u)
    return CROSS[0],(2.+shift,8.-5.*shift),CROSS[2],CROSS[3]


def fraction(i,u):
    if i<=15:return .5*ease(i-14+u)
    if i<=18:return ease(i-16+u)
    if i<=32:return .5
    if i<=36:return .5-.25*ease(i-33+u)
    if i<=40:return ease((i-37+u)/2)
    if i<=45:return .5
    if i<=52:return .25
    if i<=55:return ease((i-53+u)/2)
    return .5


def clock_fraction(i,u):
    if i<72:return 0.
    if i==72:return u*.25
    if i<75:return .25
    if i==75:return .25+u*.5
    if i==76:return .75+u*.25
    return 1.


def flatten(row):
    return [v for p in row for v in p]


def pose(i,tick):
    if i not in TICKS or not 0<=tick<=TICKS[i]:raise ValueError((i,tick))
    u=tick/TICKS[i]
    view=VIEWS[i]
    pts=controls(i,u)
    f=fraction(i,u)
    parts=net(pts,f)
    x,y=parts[-1][0]
    theta=degrees(atan2(pts[1][1]-pts[0][1],pts[1][0]-pts[0][0]))
    elapsed=clock_fraction(i,u)
    a,b=elapsed*16,clock(elapsed)*16
    return dict(id=i,tick=tick,view=view,t=ease(u),u=u,f=f,controls=flatten(pts),
                dots=flatten(parts[1]),pair=flatten(parts[2]) if len(parts)==4 else [],
                x=x,y=y,heading=theta,elapsed=elapsed,linear=a,curved=b,
                separation=dist((x,y),pts[1]),height=pts[1][1])


def testposes():
    for i,last in TICKS.items():
        marks={0,last//4,last//2,3*last//4,last}
        if i in DYNAMIC:marks.update(range(0,last,8))
        for tick in sorted(marks):yield pose(i,tick)
