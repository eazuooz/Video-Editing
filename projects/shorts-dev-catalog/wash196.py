"""A toy paint yard, 60 Hz. X right, Y up, Z away, centimetres.

The floor runs toward a wall at z=100. Their two maps have separate
addresses. Row zero is near on the floor and low on the wall. Color is
last writer wins, 0 clean, 1 blue and 2 orange. The separate field demo
is a transient contour, never an input to the coverage counter.
"""
from functools import lru_cache
from math import cos, hypot, radians, sin
from random import Random
from typing import NamedTuple

FPS,END=60,330
W,H,CELL=200,100,10
FLOOR,WALL='floor','wall'
SURFACES=(FLOOR,WALL)
CASES=('count','round','splash','hard','blend')
SEED=196
LIMIT=6


class Stamp(NamedTuple):
    tick:int
    surface:str
    ink:int
    x:int
    v:int
    rx:int
    rv:int
    degrees:int=0


def _splash():
    rng=Random(SEED)
    yield Stamp(30,WALL,1,100,50,30,30)
    for i in range(24):
        a=radians(rng.randrange(360))
        # Centers stay on the panel. Outer parts can run off the edge.
        d=rng.randint(32,min(68,int(45/max(.01,abs(sin(a))))))
        r=rng.randint(9,14)
        yield Stamp(32+i*2,WALL,1,100+round(d*cos(a)),50+round(d*sin(a)),
                    r,max(7,r//2),rng.randrange(180))


SPLASH=tuple(_splash())
COUNT=(Stamp(30,FLOOR,1,60,50,30,30),Stamp(60,FLOOR,1,60,50,30,30),
       Stamp(90,FLOOR,1,100,50,30,30),Stamp(120,FLOOR,2,100,50,30,30),
       Stamp(150,WALL,1,60,50,30,30))
# The hose sweeps a full-height, ten-centimetre strip every three ticks.
RINSE=tuple(Stamp(t+3*i,name,0,5+10*i,50,5,50)
            for t,name in ((180,WALL),(270,FLOOR)) for i in range(20))
STAMPS={'count':COUNT+RINSE,'round':SPLASH[:1]+RINSE[:20],'splash':SPLASH+RINSE[:20]}


def _size(cell):
    if type(cell)!=int or cell not in (5,10):
        raise ValueError('Use 5 cm or 10 cm cells')
    return W//cell,H//cell


def world(surface,x,v):
    if surface not in SURFACES or not (0<=x<=W and 0<=v<=H):
        raise ValueError('Outside the yard')
    return [x,0,v] if surface==FLOOR else [x,v,H]


def address(surface,x,v,cell=CELL):
    """Local texel, with coordinates on the far boundary clamped to the last cell."""
    world(surface,x,v)
    w,h=_size(cell)
    return min(int(v//cell),h-1)*w+min(int(x//cell),w-1)


@lru_cache(None)
def indices(brush,cell=CELL):
    """Sample cell centers. Clip at the boundary, never wrap to the other face."""
    w,h=_size(cell)
    a=radians(brush.degrees)
    c,s=cos(a),sin(a)
    touched=[]
    for i in range(w*h):
        dx,dv=(i%w+.5)*cell-brush.x,(i//w+.5)*cell-brush.v
        if not brush.ink:
            inside=abs(dx)<=brush.rx and abs(dv)<=brush.rv
        else:
            u=(dx*c+dv*s)/brush.rx
            v=(dv*c-dx*s)/brush.rv
            inside=u*u+v*v<=1+1e-12
        if inside:
            touched.append(i)
    return tuple(touched)


@lru_cache(None)
def _run(case,cell):
    w,h=_size(cell)
    maps={k:bytearray(w*h) for k in SURFACES}
    rows=[]
    for brush in STAMPS[case]:
        layer=maps[brush.surface]
        touched=indices(brush,cell)
        covered=sum(layer[i]!=0 for i in touched)
        changed=sum(bool(layer[i]) and layer[i]!=brush.ink for i in touched)
        for i in touched:
            layer[i]=brush.ink
        rows.append((brush,bytes(maps[FLOOR]),bytes(maps[WALL]),len(touched),covered,changed))
    return tuple(rows)


def field(x,y,gap):
    """Two overlapping tents. Scores are 10 at a center and 0 at 50 cm."""
    return [max(0,10-hypot(x-c,y-50)/5) for c in (100-gap/2,100+gap/2)]


def _contour(case,tick):
    # Hold the closest pose for 30 ticks. The center sample is on the axis.
    gap=80-min(60,tick,max(0,150-tick))/3
    combine=max if case=='hard' else sum
    line=[int(combine(field(x,50,gap))>=LIMIT-1e-10) for x in range(W+1)]
    parts=sum(a<b for a,b in zip(line,line[1:]))
    mid=field(100,50,gap)
    return dict(case=case,tick=tick,gapCm=gap,centersCm=[100-gap/2,100+gap/2],
                each=mid,value=combine(mid),limit=LIMIT,bridge=bool(line[100]),
                axis=line,axisRuns=parts)


def frame(case,tick,cell=CELL):
    """Fresh JSON values, after this tick. Count data and shape data stay separate."""
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Unknown run or tick')
    w,h=_size(cell)
    if case not in STAMPS:
        return _contour(case,tick)
    blank=bytes(w*h)
    row=next((r for r in reversed(_run(case,cell)) if r[0].tick<=tick),
             (None,blank,blank,0,0,0))
    brush,floor,wall,n,over,changed=row
    if not brush or brush.tick!=tick:
        brush=None
        n=over=changed=0
    washing=brush and brush.ink==0
    both=floor+wall
    count=len(both)-both.count(0)
    return dict(case=case,tick=tick,cellCm=cell,grid=[w,h],floor=list(floor),wall=list(wall),
                operation=brush._asdict() if brush else None,touched=n,overlap=over,
                added=0 if washing else n-over,recolored=0 if washing else changed,
                erased=over if washing else 0,blue=both.count(1),orange=both.count(2),
                floorCount=w*h-floor.count(0),wallCount=w*h-wall.count(0),
                marked=count,cells=len(both),areaCm2=count*cell*cell,
                percent=count*100/len(both))


def report():
    def measure(case,t,cell=CELL):
        r=frame(case,t,cell)
        return {k:r[k] for k in ('tick','touched','overlap','added','recolored','erased',
                                  'floorCount','wallCount','blue','orange','marked','percent')}
    def shape(case,t):
        r=frame(case,t)
        return {k:r[k] for k in ('tick','gapCm','each','value','bridge','axisRuns')}
    coarse,fine=frame('count',150),frame('count',150,5)
    a,b=coarse['floorCount'],fine['wallCount']
    return dict(fps=FPS,lastTick=END,surfaceCm=[W,H],cellCm=CELL,grid=coarse['grid'],
                totalCells=coarse['cells'],seed=SEED,drops=len(SPLASH)-1,
                wall={k:measure(k,78) for k in ('round','splash')},
                count=[measure('count',t) for t in (0,30,60,90,120,150,195,237,291,327)],
                cutoff=LIMIT,hard=shape('hard',60),
                blend=[shape('blend',t) for t in (0,30,60,120,150)],
                resolution=dict(tenCm=coarse['percent'],fiveCm=fine['percent'],
                                mixed=[a,b],raw=(a+b)*100/(len(coarse['floor'])+len(fine['wall'])),
                                weighted=(a*CELL**2+b*5**2)*100/(2*W*H)),
                scope='Equal-area surface samples, including both faces in the denominator. '
                'The transient contour is a separate visual example. No game scoring inferred.')
