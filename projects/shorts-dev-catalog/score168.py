"""Projected strip on the left, measured 12 x 10 display on the right.

The teaching scene magnifies individual sample sites on D2-D4 and D10-D11.
Motion ticks are distinct from cue progress and always refer to the same sweep.
"""
from functools import lru_cache
import wire168 as model

MODEL=model.report()
BASE=(345,735)
LEFT,RIGHT,CELL=464,852,28
LEFT_EDGE=LEFT-6*CELL
RIGHT_EDGE=RIGHT-6*CELL
MACRO=140
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
CLOCK=((0,4,8,16),(0,0,0,0),(0,0,0,0),(0,4,8,8),
       (8,8,16,32),(0,0,4,8),(0,3,6,8),(0,0,4,8),(0,0,8,8),
       (0,0,0,0),(0,6,8,8),(0,12,24,32),(0,8,16,24),
       (24,41,41,41),(40,40,41,48),(38,38,39,40),(40,40,41,41),(0,8,16,24))
METHODS=('one exact','one exact','one exact','one exact','one exact','one exact',
         'one exact','one post','one post','one four','one four','one four',
         'one history','one history','history reset','sparse joined','repeat joined','four history')
ZOOM=(2,3,4,10,11)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an experiment cue and integer progress 0..60')
    v=VIEWS[i]
    a,b=CLOCK[v-1][i%3:i%3+2]
    k=a+((b-a)*tick+30)//60
    scene='bar' if v in (6,8,16,17) else 'slant' if v==7 else 'wire'
    return dict(id=i,view=v,tick=tick,clock=k,scene=scene,trials=METHODS[v-1].split())


@lru_cache(None)
def missed(method,tick):
    if method not in ('one','four') or not 0<=tick<=model.STOP:
        raise ValueError('Unexpected dropout sweep')
    return sum(not any(row[0] for row in model.frame('wire',k)[method]) for k in range(tick+1))


def state(row,j):
    n,k,scene=row['trials'][j],row['clock'],row['scene']
    f=model.frame(scene,k)
    zoom=row['view'] in ZOOM
    taps=4 if zoom and n=='four' else 1 if zoom and n=='one' else 0
    count=mistakes=0
    if n=='sparse':
        values=[v if x%2==k%2 else -1. for line in f['one'] for x,v in enumerate(line)]
    elif n in ('joined','repeat'):
        p=model.interleave(scene,k)
        values=[v for line in p[n] for v in line]
        mistakes=p[n+'Misses']
    else:
        values=[v for line in f[n] for v in line]
    if row['view']==12:
        count=missed(n,k)
    return dict(name=n,origin=f['origin'],slope=f['slope'],width=f['width'],
                values=[float(v) for v in values],zoom=zoom,taps=taps,missed=count,mistakes=mistakes)


def sample_points(row,j):
    # Order matches marker readback. The two columns are grid columns 5 and 6.
    if row['view'] not in ZOOM:
        return
    n=row['trials'][j]
    sites=model.CENTER if n=='one' else model.FOUR if n=='four' else ()
    for y in (2,3):
        for x in (5,6):
            p=model.probe(row['scene'],row['clock'],x,y)
            hits=[p['one']] if n=='one' else p['hits']
            for (u,v),hit in zip(sites,hits):
                yield LEFT+(x+u-6)*MACRO,BASE[j]+(y+v-3)*MACRO,hit


def cable(r,j,u):
    # Point on the centreline, parameterised by fraction across the left aperture.
    side=MACRO if r['zoom'] else CELL
    span=2 if r['zoom'] else model.W
    x=model.W/2+(u-.5)*span
    y=r['origin']+x*r['slope']
    return LEFT+(u-.5)*span*side,BASE[j]+(y-(3 if r['zoom'] else model.H/2))*side


def cell_center(j,index):
    return RIGHT_EDGE+(index%model.W+.5)*CELL,BASE[j]+(index//model.W-4.5)*CELL


def ink(v):
    # A display palette for linear coverage values. -1 means not sampled.
    if v==-1:
        return 0x526f88
    if not 0<=v<=1:
        raise ValueError('Coverage outside the unit interval')
    return sum(int(a+(b-a)*v+.5)<<shift for a,b,shift in
               ((243,14,16),(239,32,8),(216,56,0)))


def poses():
    rows=[]
    for i in VIEWS:
        last=None
        for t in range(61):
            row=pose(i,t)
            if t in (0,30,60) or row['clock']!=last:
                rows.append(row)
            last=row['clock']
    return rows
