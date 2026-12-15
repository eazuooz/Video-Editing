"""Warehouse exercise for 071. Right-handed x,z coordinates on the floor, y up."""
from math import radians, cos, sin, sqrt
from functools import lru_cache
from parcels071 import Parcel, broad, narrow, pairs, dock, sphere_contact, crates, gap

SCENES=[(3,6),(7,11),(14,18),(19,23),(26,30),(31,34),(35,38),
        (39,43),(44,47),(50,54),(55,59),(60,63),(66,71),(74,80)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for _,b in SCENES}
STATIC={3,6,7,11,14,18,23,26,29,30,33,34,35,37,42,43,50,54,57,62,63,67,69,71,75,78,80}
TICKS={i:30 if i in STATIC else 60 for i in VIEWS}
BASIC,A,B,KEEP,TOUCH,WRONG,SLIP,WALL=range(8)
WOOD,LOAD,PAPER,CAPSULE=range(4)
ROOM=crates()
ALL,MAY,HIT=map(sorted,pairs(ROOM))


def ease(x):
    return x*x*(3-2*x)


def strip():
    # Crates 10 and 11 (one-based) are candidates but have a real gap.
    offset=(ROOM[9].x+ROOM[10].x)/2
    return [Parcel(ROOM[i].x-offset,0,45) for i in (9,10)]


def slip(progress):
    # Centre follows the long edge. Both short edges stay clear of the crates.
    a=(progress-.5)*1.68
    return Parcel(a,a,45,width=.50,depth=.014,bottom=.035,height=.47)


@lru_cache(None)
def pose(i,tick):
    last=TICKS[i]
    if not 0<=tick<=last:raise ValueError('tick')
    v=VIEWS[i]
    t=tick/last
    def f(k):return float(i>k) if i!=k else ease(t)
    boxes=[];balls=[];marks=[];spans=[];lines=[]
    pitch=63.
    scale=300.
    focus=.33
    amount=0.
    flags=0
    direction=0.
    step=0
    def put(p,tone=BASIC,form=WOOD):
        boxes.extend([p.x,p.bottom,p.z,p.width,p.height,p.depth,p.angle,tone,form])
    def edge(a,b,shade=KEEP):
        lines.extend([*a,*b,shade])
    def group(all_lines,clr):
        for p in ROOM:put(p)
        for l,r in all_lines:
            edge((ROOM[l].x,.57,ROOM[l].z),(ROOM[r].x,.57,ROOM[r].z),clr)
    def outer(p):
        lo,hi,y=p.bounds()
        spans.extend([*lo,*y,*hi])
    if v==1:
        pitch=90-73*f(4)
        scale=315.
        focus=.93
        put(Parcel(0.,0.),A)
        put(Parcel(.12,0.,bottom=1.24),B,LOAD)
        amount=1.24-.55
    elif v==2:
        scale,pitch=143.,84.
        count=round(11*f(8)+10*f(9)+45*f(10))
        group(ALL[:count],A)
        step=count
    elif v in (3,4):
        pitch=66.-30*f(17)+37*f(19)
        direction=90*(.5*f(19)+.2*f(20)+.3*f(22))
        p=Parcel(0.,0.,direction,width=1.6,depth=.74,height=.7)
        put(p,A)
        outer(p)
        scale=339.
        flags=int(i>=15)+int(i>=16)+int(i>=17)
    elif v==5:
        pitch=80.
        scale=272.
        x=.64+.34*f(28)
        l,r=Parcel(-x,0.),Parcel(x,0.)
        for p,s in [(l,A),(r,B)]:put(p,s);outer(p)
        amount=gap(l.bounds()[0],r.bounds()[0])
        flags=int(i>=27)+int(i>=28)
    elif v==6:
        pitch,scale=84.,143.
        count=round((len(ALL)-len(MAY))*(1-f(31)))
        kept=MAY+[p for p in ALL if p not in MAY][:count]
        group(kept,KEEP)
        step=len(kept)
        for p in ROOM:outer(p)
    elif v in (7,8):
        pitch,scale=82.+8*f(37),293.+37*f(36)
        left,right=strip()
        for p,s in [(left,A),(right,B)]:put(p,s);outer(p)
        flags=int(i<=37)
        if i==38:put(slip(f(38)),SLIP,PAPER)
        axis=left.axes()[1]
        # Project on a short axis normal to each long face.
        a,b=left.span(axis),right.span(axis)
        amount=gap(a,b)
        direction=135.
        if v==8:marks.extend([*a,*b])
    elif v==9:
        pitch=82.
        if i==47:
            scale=143.
            group(HIT,TOUCH)
            step=len(HIT)
        else:
            scale=284.
            l,r=ROOM[5:7]
            pitch=82.-53*f(46)
            for p,s in [(l,A),(r,B)]:put(p,s);outer(p)
            flags=int(i>=45)+int(i>=46)
            amount=-gap(l.bounds()[0],r.bounds()[0])
    elif v in (10,11,12):
        pitch,scale,focus=22.,533.,.56
        offset=.68-.18*f(53)-.05*f(55)+.05*f(59)-.05*f(60)
        first=[-.26,.56,0.]
        second=[first[0]+offset,first[1],0.]
        for pos,r,tone in [(first,.3,A),(second,.2,B)]:balls.extend([*pos,r,tone])
        amount=.5-offset
        info=sphere_contact(first,second)
        if info is not None:marks.extend([*info['onA'],*info['onB'],*info['normal'],info['depth']])
        flags=int(i>=51)+int(i>=52)+int(i>=53)
    elif v in (13,14):
        pitch,scale=68.,250.
        if i in (74,75):
            pitch,focus=31.,.51
            balls.extend([-.96,.44,0.,.37,A])
            put(Parcel(0,0,width=.63,depth=.63,height=.75),B)
            put(Parcel(.96,0,width=.52,depth=.52,height=1.24),TOUCH,CAPSULE)
        else:
            for p in dock(False):put(p,WALL,LOAD)
            flags=int(66<=i<=69)
            if flags:outer(dock(True)[0])
            if i in (68,69,70,71):
                edge((-1.,.57,-.68),(1.,.57,-.68),WRONG if i>=70 else TOUCH)
            else:
                z=-1.2+1.60*f(77)
                put(Parcel(0,z,width=.5,depth=.4,height=.48),A)
                amount=.4-z
                step=int(narrow(Parcel(0,z,width=.5,depth=.4,height=.48),dock(False)[2]))
    return dict(id=i,tick=tick,view=v,progress=t,scale=scale,pitch=pitch,focus=focus,
                boxes=boxes,balls=balls,lines=lines,marks=marks,spans=spans,
                amount=amount,flags=flags,step=step,direction=direction)


def testposes():
    for i,last in TICKS.items():
        out=set(range(0,last+1,10))|{last//2}
        if i in (4,8,10,19,22,28,31,38,46,53,55,59,70,77):
            out.update(range(0,last+1,4))
        for t in sorted(out):yield pose(i,t)
