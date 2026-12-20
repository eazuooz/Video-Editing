"""Episode 120. Two synchronized views of the numbered-token experiment.

One unit is one mark on the bench. The order demonstrations are constructed
examples. Probabilities come from the exact counts in tokens120, never from
the positions of the sample chips.
"""
import math
import random
from functools import lru_cache

import tokens120 as model

CUES = ((4,6),(7,10),(11,12),(13,16),(17,20),(21,25),(28,31),(32,34),
        (35,40),(41,44),(45,47),(48,49),(50,53),(54,56),(57,59),(60,65),(66,68))
VIEWS = {i:j for j,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
EXTRA = {5:(9,52),7:(48,),8:(19,43,50),10:(24,),11:(21,),14:(6,54),
         18:(12,),19:(19,39,58),25:(1,3,59),28:(48,),32:(12,24,36,48,59),
         33:(55,),34:(1,24,45),38:(20,),42:(29,31),45:(25,55),47:(15,45),
         52:(40,),54:(12,24,40),60:(20,),63:(15,45),67:(25,55)}
ALL = tuple(range(1,8))
MIX = (6,2,5,4,3,7,1)
OUT = (3,6,5,2,7,4,1)
MISSES = (5,3,4,6,7,2,6,4,2,7)
EMPTY = 459
LENGTH = 31
PRIOR = model.GUARDED+model.REPEAT
EXTREME = model.FIRST+model.LAST
CRITICAL = model.rising()
RATIO = CRITICAL['meanPercent']/100
GOLD,MINT,WOOD,PALE,RED,DIM,BLUE = range(1,8)


def clamp(x):
    return min(1.,max(0.,x))


def ease(x):
    x = clamp(x)
    return x*x*(3-2*x)


def item(kind,x,z,w,*,y=0,d=None,n=0,index=0,group=0,tint=WOOD,m=0):
    return dict(kind=kind,index=index,n=n,group=group,tint=tint,x=round(x,6),
                z=round(z,6),y=round(y,6),w=round(w,6),d=round(w if d is None else d,6),
                m=round(m,9))


def pilot():
    for i in VIEWS:
        for t in sorted({0,30,60,*EXTRA.get(i,())}):
            yield i,t


@lru_cache(1)
def example():
    # Illustrative record with one predetermined gap, indexed from zero.
    r = random.Random(120)
    a = [r.randint(1,7) for _ in range(1000)]
    a[EMPTY-1:EMPTY+LENGTH+1] = [1]+[r.randint(2,7) for _ in range(LENGTH)]+[1]
    return tuple(a)


def rack(z,side):
    yield item('shelf',.71,z,6.27,d=1.04,tint=MINT if side==0 else BLUE,group=side)
    for j in range(7):
        yield item('socket',slot(j),z,.80,y=.058,index=j,group=side,tint=DIM)


def slot(j):
    return -1.93+.88*j


def tray(i,u):
    order = MIX if 9<=i<=12 else ALL
    levels = {k:0. for k in ALL}  # 0 on the bag inventory rail, 1 in the outside tray.
    light,turn = 0,0.
    if i==4:
        levels = {k:1 for k in ALL}
    if i==5:
        levels = {k:1-ease(u*7-k+1) for k in ALL}
    if i==6:
        light = 1
    if i in (7,8,9,10,11,12,28,29,30,31):
        light = 3
        levels[3] = {7:ease(u),8:1-ease(u*2.5),9:0,10:ease(u),11:1-ease(u*2),
                     12:0,28:ease(u),29:1,30:1,31:1}[i]
        if i==8:
            turn = ease((u-.4)/.6)
            if turn>=.5:
                order = MIX
    if i in (32,33,34):
        dispensed = {32:1+5*u,33:6+u,34:7}[i]
        levels = {k:ease(dispensed-j) for j,k in enumerate(OUT)}
        if i==34:
            levels = {k:1-ease(u*14-j) for j,k in enumerate(OUT)}
            turn = ease((u-.52)/.48)
            if turn>=.5:
                order = MIX
        light = 1
    return order,levels,light,turn


def single(i,u):
    order,levels,light,turn = tray(i,u)
    yield item('pouch',-3.34,.02,1.72,m=math.sin(math.pi*turn) if i!=4 else ease(u))
    # The mint extension represents the opened inventory. Its pegs count
    # tokens still on that rail. The blue rail only holds withdrawn tokens.
    stock = sum(p==0 for p in levels.values())
    yield item('ledger',-3.345,1.205,1.665,n=stock,tint=MINT,y=.17,m=ease(u) if i==4 else 1)
    yield from rack(.85,0)
    yield from rack(-.85,1)
    for j,k in enumerate(order):
        p = levels[k]
        lift = .50*math.sin(math.pi*p)
        transit = 0<p<1
        tint = GOLD if k==1 and i>=6 else MINT if k==light else WOOD
        if .34<turn<.66:
            tint = DIM
        flip = math.sin(math.pi*turn)
        yield item('token',slot(j),.85-1.7*p,.744,y=.305+lift+.19*flip,n=k,index=j,
                   group=2 if transit else int(p),tint=tint,m=flip)
    if i in (6,9,11,12,29,30,31,32,33):
        if i in (11,30,32):
            for j,k in enumerate(order):
                if levels[k]==0 and (j+1)<=math.ceil(7*u):
                    yield item('pin',slot(j),1.58,.139,y=.084,index=j,tint=MINT)
        else:
            j = order.index(light)
            z = .85-1.7*levels[light]
            if levels[light] in (0,1):
                yield item('pointer',slot(j),z+.62,.26,y=.26,index=j,tint=GOLD if light==1 else MINT)


def misses(i,u):
    count = 0 if i==13 else min(10,int(10*u+1e-6)) if i==14 else 10
    for side,x in enumerate((-2.11,2.11)):
        yield item('pouch',x,1.04,1.15,group=side,m=ease(u) if i==15 else int(i>15))
        yield item('shelf',x,-.29,4.02,d=.87,group=side,tint=BLUE if side else MINT)
        for j in range(7):
            yield item('token',x+.548*(j-3),-.29,.50,y=.24,n=j+1,index=j,
                       group=side,tint=GOLD if j==0 else WOOD)
        for j,k in enumerate(MISSES[:count if side else min(count,1)]):
            yield item('miss',x+.357*(j-4.5),-1.30,.268,y=.09,n=k,index=j,group=side,tint=RED)
        if i==16:
            yield item('pointer',x-1.644,.345,.26,y=.31,tint=GOLD,group=side)


def start(i,u):
    return round(969*ease(u)) if i==25 else EMPTY


def beads(i,u,panel):
    a = example()
    pos = start(i,u)
    count = 0 if i<=18 else round(31*u) if i==19 else 31
    overview = panel==1
    indices = range(1000) if overview else range(max(0,pos-1),min(1000,pos+32))
    for k in indices:
        selected = pos<=k<pos+31
        accent = a[k]==1 and (i>=19 or (i==18 and u>.22))
        tint = GOLD if accent else MINT if k-pos<count and selected else PALE if selected else DIM
        if i==17 and k==EMPTY-1+int(31*u):
            tint = RED
        if overview:
            x,z = (k%50-24.5)*.163,(9.5-k//50)*.185
            size = .128
        else:
            j = k-pos
            row,col = divmod(max(j,0),10)
            if j<0:
                row,col = 0,-1.3
            if j>=30:
                row,col = 2,10 if j==30 else 11.3
            x,z = (col-5)*.59,(1-row)*1.08
            size = .46
        yield item('bead',x,z,size,y=size*.42,n=a[k],index=k,group=int(selected),tint=tint)
    if overview:
        for r in range(pos//50,(pos+30)//50+1):
            lo,hi = max(pos,r*50),min(pos+30,r*50+49)
            x = ((lo+hi)/2-r*50-24.5)*.163
            yield item('ruler',x,(9.5-r)*.185,(hi-lo+1)*.163,d=.192,y=.08,index=lo,n=hi-lo+1,tint=RED)
    elif i>=19:
        for j in range(3):
            n = min(10,max(0,count-j*10))
            if n:
                yield item('bar',(.5*(n-1)-5)*.59,(1-j)*1.08-.405,n*.59-.11,d=.058,y=.018,
                           index=j,n=n,tint=MINT)
        if count==31:
            yield item('bar',2.95,-1.485,.437,d=.058,y=.018,index=3,n=1,tint=GOLD)


def pair(i,u):
    turn = ease(u) if i==42 else 0
    seq = PRIOR if i<42 or i==42 and turn<.5 else EXTREME
    if i==47:
        turn = ease(u*2) if u<=.5 else ease(2-2*u)
        if turn>.5:
            seq = (1,)+tuple(reversed(model.FIRST[1:]))+tuple(reversed(model.LAST[:6]))+(1,)
    known = {35:round(6*u),36:6,37:6+int(u>=.3),38:7+int(u>=.3),
             39:8+int(u>=.5),40:9+int(5*u)}.get(i,14)
    tally = round(u*12) if i in (45,67) else 12 if i in (46,47,68) else 0
    for side,z in enumerate((.89,-.89)):
        yield item('pouch',-3.39,z,1.33,group=side)
        yield from rack(z,side)
    yield item('bend',3.87,0,.35,y=.16,d=1.78,tint=PALE)
    for j,k in enumerate(seq[:known]):
        side = int(j>=7)
        x,z = slot(j if not side else 13-j),.89*(1-2*side)
        flip = 0 if i==47 and k==1 else math.sin(math.pi*turn)
        tint = GOLD if k==1 else MINT if 1<=j<=tally else WOOD
        if flip>.87:
            tint = DIM
        yield item('token',x,z,.744,y=.305+.19*flip,n=k,group=side,index=j,tint=tint,m=flip)
        if 1<=j<=tally:
            yield item('bar',x,z-.58,.806,d=.082,y=.076,n=j,index=j,group=side,tint=MINT)
        if (i,j) in ((37,6),(38,7),(39,8),(43,0),(44,13),(66,0),(66,13),(68,0),(68,13)):
            yield item('pointer',x,z+.58,.25,y=.27,index=j,tint=GOLD if k==1 else RED)


def matrix(x,group):
    yield item('matrix',x,-.36,2.78,y=.038,group=group,tint=DIM)


def steps(x,p,group,color):
    yield from matrix(x,group)
    for j in range(math.ceil(p)):
        r,c = divmod(j,10)
        part = min(1.,p-j)
        yield item('cell',x+(.5*part+c-5)*.278,(4.5-r)*.278-.36,.278*part,d=.278,
                   y=.103,index=j,group=group,tint=color)


def chance(i,u):
    if (i==53 and u>=.5) or (i==54 and u<.4):
        return 28
    if (i==52 and u>=.5) or i==53:
        return 19
    return 10


def critical(i,u):
    if i==48 or i==49:
        yield item('target',0,.585,1.85,y=.15,tint=RED)
        total = int(u*8) if i==49 else 0
        for j in range(8):
            yield item('miss' if j<total else 'socket',(j-3.5)*.9,-1.15,.716,y=.13,
                       index=j,tint=RED if j<total else DIM)
        return
    if i<=56:
        p = chance(i,u)
        yield from steps(-2.14,p,0,MINT)
        if i<55:
            success = i==54 and u>=.20
            yield item('target',2.14,-.34,2.18,y=.18,tint=GOLD if success else RED)
            if i>=52:
                for j,roll in enumerate((74,58,13)):
                    done = (j==0 and (i>52 or u>=.5) or j==1 and (i>53 or i==53 and u>=.5) or j==2 and success)
                    good = j==2 and done
                    yield item('success' if good else 'miss' if done else 'socket',2.14+.8*(j-1),1.45,
                               .52,y=.19,index=j,n=roll,tint=GOLD if good else RED if done else DIM)
        else:
            yield from steps(2.14,100*RATIO,1,GOLD)
        return
    for side,x in enumerate((-2.14,2.14)):
        rate = .10 if side else RATIO
        yield from matrix(x,side)
        for j in range(3):
            success = j==0 and (i>=59 or i==58 and u>=.3)
            reveal = j>0 and (i>=60 or i==59 and u>=.4*(j-1))
            yield item('success' if success else 'query' if reveal else 'socket',x+.76*(j-1),
                       1.455,.519,y=.18,index=j,group=side,tint=GOLD if success else PALE if reveal else DIM)
        a = i>=60 if not side else i>=62
        b = i>60 or i==60 and u>=.4 if not side else i>=63
        length = 2.78*rate
        cx,cz = x-1.39+length/2,1.03-length/2
        tint = MINT if not side else GOLD
        if a:
            yield item('bar',cx,1.075,length,d=.06,y=.138,group=side,tint=tint)
        if b:
            yield item('bar',x-1.435,cz,.06,d=length,y=.138,group=side,tint=tint)
        if a and b:
            yield item('area',cx,cz,length,y=.13,group=side,tint=tint)


def scene(i,tick,panel):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60 or panel not in (0,1):
        raise ValueError('Bad 120 cue or clock')
    v = VIEWS[i]
    u = tick/60
    if v in (1,2,3,7,8):
        rows = single(i,u)
    elif v==4:
        rows = misses(i,u)
    elif v in (5,6):
        rows = beads(i,u,panel)
    elif v in (9,10,11,17):
        rows = pair(i,u)
    else:
        rows = critical(i,u)
    return dict(id=i,tick=tick,view=v,panel=panel,items=list(rows))
