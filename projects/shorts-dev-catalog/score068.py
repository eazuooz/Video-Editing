"""A real-world rack of 16 balloons, a roster, and independently ranked slots."""
from functools import lru_cache
from math import pi, sin, cos
from festival068 import Roster, independent_coins, rank_of, route, shuffled_slots, offset

SCENES=[(3,6),(9,12),(13,17),(18,22),(25,30),(31,34),(37,41),(42,47),
        (50,53),(54,59),(60,64),(65,69),(72,74),(75,78),(79,82)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
MOVING={3,4,5,6,9,11,12,13,15,17,18,21,22,25,26,27,28,29,30,32,33,
        37,38,39,40,41,42,43,45,47,51,52,53,54,56,57,59,61,62,63,65,66,
        67,68,69,72,73,74,75,76,78,80,81,82}
TICKS={i:60 if i in MOVING else 30 for i in VIEWS}
LABELS=list(range(1,17))
numbers=Roster(LABELS)
assert numbers.remove(6)==16
numbers.add(17)
POST=list(numbers.snapshot())
COINS=independent_coins(16,0)
ORDER,SWAPS=shuffled_slots(16,0)
RANKS=[rank_of(k,16) for k in range(16)]
MANY=[int(x) for x in independent_coins(4096,0)]
LARGE=[rank_of(x,4096) for x in range(4096)]
_,WORK=shuffled_slots(4096,0)
assert len(WORK)==4085 and sum(MANY)==2037 and sum(COINS)==9


def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3.-2.*x)


def layout(k):
    # Row zero is at the back. The name tag always stays with its own balloon.
    row,col=divmod(k,4)
    return ((col-1.5)*2.2,(1.5-row)*2.15)


def permuted(k,t):
    # Swap coordinates, then rotate each row by a whole number of slots.
    phase=min(4,max(0,t))
    step=min(int(phase),3)
    row,col=route(k,16)[step]
    a=smooth((phase-step)*2)
    return (row+(col-row)*a, col+(row-col)*a+offset(col,step,4)*smooth((phase-step)*2-1))


@lru_cache(None)
def wide_count(i,tick):
    t=tick/TICKS[i]
    if i in (31,32,33,34):
        limit=0 if i==31 else int(4096*(.55*t if i==32 else .55+.45*t if i==33 else 1))
        return limit, sum(MANY[:limit])
    if i in (79,80,81,82):
        limit=int(4096*(0 if i==79 else t if i==80 else 1))
        return limit,sum((r<2048)!=(i==82 and t>=.5) for r in LARGE[:limit])
    return 0,0


def pose(i,tick):
    if type(tick)!=int or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    v=VIEWS[i]
    t=tick/TICKS[i]
    def at(a,b=None):
        return max(0.,min(1.,(i-a+t)/((b or a)-a+1)))
    mode={6:'many',8:'work',9:'fold',10:'rank',11:'rank',12:'rank',15:'many'}.get(v,'rack')
    origin=LABELS[:]
    slots=LABELS[:]
    on=set()
    pop=0.
    grow=1.
    flip=False
    phase=0.
    turns=0
    large,count=wide_count(i,tick)
    if v==1:
        on=set(range(int(8*at(5))))
    elif v==2:
        # A preview of the departing balloon. Rewind to the same lineup for the ledger.
        pop=smooth(at(9))*(1.-smooth(at(10)))
        slots=[tag if k<int(16*at(12)) else 0 for k,tag in enumerate(LABELS)]
    elif v==3 or v==4:
        pop=smooth(at(13))
        if i>=13 and pop>=.5:
            slots[5]=0
        if at(17)>=1.:
            slots[5]=16
            slots[15]=0
        if i>=21:
            grow=smooth(at(21))
            origin[5]=17
            pop=0.
            if grow>=.5:
                slots[15]=17
    else:
        origin[5]=17
        slots=POST[:]
    if v==5:
        coins=min(16,int(16*at(25,28)))
        on={origin.index(slots[k]) for k in range(coins) if COINS[k]}
    if v==7:
        turns=int(len(SWAPS)*at(40))
        for x,y in SWAPS[:turns]:
            slots[x],slots[y]=slots[y],slots[x]
        if i==41:
            on={origin.index(tag) for tag in slots[:int(8*t)]}
    if v==8:
        turns=int(len(WORK)*at(42,43))
    if v==10:
        phase=.5*at(54)+.5*at(56,58)
    if v==11:
        phase=1.-.5*at(62)-.5*at(63)
    if v==12:
        phase=4*at(65,66)
        if i>=68:on={origin.index(slots[k]) for k,r in enumerate(RANKS) if r<int(8*at(68))}
    if v in (13,14):
        flip=at(76)>=.5
        on={origin.index(slots[k]) for k,r in enumerate(RANKS) if k<int(16*at(74)) and (r<8)!=flip}
    if v==15:flip=i==82 and t>=.5
    coords=[]
    elapsed=sum(TICKS[j] for j in VIEWS if SCENES[v-1][0]<=j<i)+tick
    bend=smooth(at(72)) if v==13 else 0.
    for k,idx in enumerate(origin):
        x,z=layout(k)
        if k==5 and idx==6:
            up=pop
            size=1.-pop
        else:
            up=0.
            size=grow if idx==17 else 1.
        x+=bend*.59*sin((k//4)*1.6+1.8)
        coords.extend([x,1.2+.07*sin(k*.91+elapsed*pi/60)+up*1.4,z,size])
    tiles=[]
    for k in range(16):
        display=phase
        if v==10 and i>=56:
            display=.5+.5*(at(56) if k%4==0 else at(59))
        tiles.extend(permuted(k,display))
    return dict(id=i,tick=tick,view=v,mode=mode,progress=t,phase=phase,turns=turns,
                coins=''.join(map(str,MANY)) if v==6 else '',
                active=large,count=count,flip=flip,labels=origin,slots=slots,rank=RANKS,
                lit=[int(k in on) for k in range(16)],coords=coords,tiles=tiles,
                coin=smooth(at(6)) if v==1 else at(75) if v==14 else 0.,
                pitch=48+14*smooth(at(3)) if v==1 else 62)


def testposes():
    for i,last in TICKS.items():
        ticks=set(range(0,last+1,10))|{last//2}
        if i in (9,13,17,21,28,40,54,56,62,65,66,68,74,76,82):
            ticks.update(range(0,last,4))
        for k in sorted(ticks):
            yield pose(i,k)
