"""Scene states for the driving inputs and the five-by-five turn sign."""
from math import floor
from signals058 import DELAYED, EARLY, read_row, read_sign

SCENES = [range(a,b+1) for a,b in
          ((4,8),(11,16),(19,24),(25,30),(33,39),(40,44),(45,52),(55,59),(60,63))]
VIEWS = {i:v for v,scene in enumerate(SCENES,1) for i in scene}
GAME = set(range(1,66))-set(VIEWS)
ENDS = {scene[-1] for scene in SCENES}
TICKS = {i:48 for i in VIEWS}
TICKS.update({8:75,13:54,15:54,22:54,34:80,40:60,42:60,56:56,57:60,58:60,61:50,62:50})
CLOCK = set()

# Entry and exit positions in the five-step record. Different actions can
# use the same sampling speed. A hold stays exactly over one road tile.
TRAVEL = {4:(0,0),5:(0,0),6:(0,1),7:(1,2),8:(0,5),
          11:(5,5),12:(0,0),13:(0,2),14:(2,3),15:(3,5),16:(5,5),
          19:(0,1),20:(1,2),21:(2,3),22:(3,5),23:(5,5),24:(5,5),
          25:(0,0),26:(0,0),27:(0,0),28:(0,0),29:(0,0),30:(0,1),
          33:(0,0),34:(0,5)}


def span(i):
    return 0,TICKS[i]


def strip(code):
    return [int(c=='R') for c in code]


def pose(i,tick):
    v=VIEWS[i]
    if not 0<=tick<=TICKS[i] or type(tick)!=int:
        raise ValueError(tick)
    t=tick/TICKS[i]
    progress=TRAVEL.get(i,(0,0))
    p=progress[0]+(progress[1]-progress[0])*t
    first=EARLY if i in (6,7) else DELAYED
    r=dict(id=i,view=v,tick=tick,t=t,travel=p,
           first=strip(first),second=strip(EARLY),
           pathA=list(read_row(first,5).route),pathB=list(read_row(EARLY,5).route),
           count=0,phase=-1,index=-1,lit=0,lamps=[])
    if i in TRAVEL:
        r['index']=min(4,max(0,floor(p))) if i>=6 else -1
        if p==progress[1] and progress[1]>progress[0]:r['index']-=int(p<5)
        if v==4:
            r['phase']={25:-1,26:0,27:0,28:0,29:0,30:1}[i]
            r['index']=0 if i>=27 else -1
        return r
    if v in (5,6,7):
        a=b=0
        if i==40:a=floor(5*t)
        if i>40:a=5
        if i==42:b=floor(5*t)
        if i in (43,44):b=5
        if v==7:
            a={45:0,46:0,47:0,48:1,49:2,50:2,51:2,52:3}[i]
            r['phase']=1 if i in (46,49,52) else 0
            r['index']=min(4,a) if r['phase']==0 else max(0,a-1)
        elif i in (37,38):
            r['index']=0 if i==37 else 2
        elif v==6:r['index']=max(0,(b if i>=42 else a)-1)
        r['lamps']=list(read_row(DELAYED,a).lamps)+list(read_row(EARLY,b).lamps)
        r['count']=a+b
    elif v>=8:
        if i==55:
            r['lamps']=[-1]*25
            r['lamps'][2]=1
        else:
            # The slow pass is one uninterrupted row-major traversal.
            count={56:floor(5*t),57:5+floor(10*t),58:15+floor(10*t),59:25,
                   60:0,61:floor(2*t),62:2+floor(3*t),63:5}[i]
            r['count']=count
            rows=read_sign(count,v==9)
            r['lamps']=[x for row in rows for x in row]
            r['index']=max(0,count-1)
    r['lit']=r['lamps'].count(1)
    return r


def testposes():
    for i,d in TICKS.items():
        ticks={0,d//4,d//2,3*d//4,d}
        if i in (8,13,15,20,21,22,30,34,40,42,56,57,58,61,62):
            ticks.update(range(0,d,3))
        for tick in sorted(ticks):
            yield pose(i,tick)
