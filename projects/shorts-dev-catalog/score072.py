"""Mountain courier study. Camera points are calculated from the same poses as the Unity props."""
from itertools import accumulate
from math import sin, cos, pi, radians
from functools import lru_cache
import courier072 as sim

SCENES=[(3,8),(9,13),(16,20),(21,25),(26,28),(29,33),(36,39),(40,45),
        (48,51),(52,56),(57,59),(62,66),(67,74),(77,80)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for _,b in SCENES}
STILL={3,7,10,13,16,17,23,26,28,33,36,40,44,45,49,52,56,57,67,69,70,74,79}
TICKS={i:30 if i in STILL else 60 for i in VIEWS}
CART,CRATE,HILL,FLAG,PAD,CARD,COUPON,PILE,FUEL,SEAL=range(10)
SEA,SKY,AMBER,CORAL,DARK,GRAY,GREEN,GOLD,WOOD,SNOW=range(10)
PLANS=sim.choose_map(664)
CANDIDATES=list(sim.offer_stream(7,10000))
SEEN=[0]+list(accumulate(int(sim.RARE in row) for row in CANDIDATES))
HAND=[sim.journey(7,[extra,0,0,0],sep,trace=True) for extra,sep in [(0,False),(1,False),(1,True)]]
PATHS=[sim.journey(7,[extra,0,0,0],sep)[0] for extra,sep in [(0,False),(1,False),(1,True)]]

def ease(x):
    x=min(1.,max(x,0.))
    return x*x*(3-2*x)

def stage(lane,floor):
    return ((lane-1)*1.37,.145*floor,-1.65+floor*.83)

def between(a,b,u):
    return tuple(x+(y-x)*u for x,y in zip(a,b,strict=True))

def route(u,path):
    steps=u*(len(path)-1)
    j=min(int(steps),len(path)-2)
    return between(stage(path[j],j),stage(path[j+1],j+1),steps-j)

@lru_cache(None)
def pose(i,tick):
    last=TICKS[i]
    if not 0<=tick<=last:raise ValueError('tick')
    v=VIEWS[i]
    t=tick/last
    def f(k):return float(i>k) if i!=k else ease(t)
    def part(start,end):return ease((t-start)/(end-start))
    things=[];lines=[];marks=[];stats=[]
    scale=167.;pitch=53.;focus=.52
    step=flags=0
    def put(form,p,shape,color,angle=0):
        things.extend([*p,*shape,angle,color,form])
    def link(p,q,color,w=.024):
        lines.extend([*p,*q,color,w])
    def sled(p,load=0):
        x,y,z=p
        put(CART,(x,y+.07,z),(.86,.49,.61),WOOD,17)
        for k in range(load):
            put(CRATE,(x+(k-.5)*.29,y+.38,z),(.27,.26,.28),AMBER,17)
    def ticket(x,z,shade,s=.75,y=.08,turn=0):
        put(CARD,(x,y,z),(.74*s,.078,1.12*s),shade,turn)
    def rail(row,numbers,used=-1):
        for j,num in enumerate(numbers):
            x=(j-1)*1.06+.42
            ticket(x,row,GREEN if j==used else SKY,.91)
            marks.extend([len(things)//9-1,num])
    def mountain(lanes,safe=(),reveal=-1,red=False):
        for floor,options in enumerate(lanes):
            for lane in options:
                q=stage(lane,floor)
                paint=DARK if 4-floor>reveal else GREEN if (floor,lane) in safe else CORAL
                if red and (floor,lane) not in safe:paint=CORAL
                put(PAD,(q[0],q[1]-.15,q[2]),(.81,.15,.54),paint)
                if floor==0:continue
                for prev in sim.next_to(lane,lanes[floor-1]):
                    end=stage(prev,floor-1)
                    good=(floor,lane) in safe and 5-floor<=reveal
                    link(q,end,GREEN if good else GRAY,.055)
    if v in (1,2,14):
        pitch=42.+14*f(5) if v==1 else 56.
        done=v==14
        measure=.52*f(5)+.19*f(6) if v==1 else 0.
        if v==1 and i==8:measure=.71*(1.-f(8))
        if done:measure=1.-f(77)+.25*f(80)
        path=(1,0,1,2,1)
        mountain(PLANS[-1] if v!=2 else ((1,),(0,1,2),(0,1),(0,2),(1,)))
        for side in (-1,1):
            put(HILL,(1.93*side,-.25,1.74),(1.04,1.08,1.23),SEA)
        put(FLAG,(.0,.58,1.67),(.55,.78,.34),GOLD)
        p=route(measure,path)
        load=(2 if i in (6,7) and f(6)>.5 else 0)
        if done and i==77 and t<.2:load=2
        sled(p,load)
        if i in (6,7,77) and (i!=77 or t<.2):
            ticket(-1.84,-1.56,AMBER,.7,.08,9)
        if done and i>=78:
            ticket(1.76,-1.64,GOLD,.68,.08+.25*f(78),-7)
            flags=sim.next_run(True)['stamps']
        if v==2:
            step=int(7*f(12))
            link(stage(1,0),stage(PATHS[0][1],1),AMBER,.043)
            if i<=10:link(stage(1,0),stage(0,1),CORAL,.043)
        stats=[round(measure*100),load,flags]
    elif v in (3,4):
        scale=180.;pitch=57.
        split=v==4
        idx=2 if split else int(i>=19)
        pulls=HAND[idx]
        prevs=[k for pre,num in pulls for k in (*pre,num)]
        rail(-1.38 if split else -1.,[q for a,q in pulls[:3]] if split else prevs[:3],0 if i==18 or i>=23 else 1 if i==20 else -1)
        if split:
            rail(-.12,[54,2,51],0 if i>=22 else -1)
        for lane in range(3):
            end=((lane-1)*1.26,.08,1.89)
            put(PAD,(end[0],0,end[2]),(.76,.1,.5),GREEN if lane==PATHS[idx][1] else DARK)
            link((0,.08,.55),end,GREEN if lane==PATHS[idx][1] else GRAY,.033)
        if split:amount=f(23)*(1.-f(24))+f(25)
        elif i in (18,19):amount=f(18)*(1.-f(19))
        else:amount=f(20)
        end=(PATHS[0 if i==19 else idx][1]-1)*1.26
        sled((end*amount,.1,.54+1.35*amount))
        step=idx
        stats=[pulls[0][0][0] if pulls[0][0] else -1,pulls[0][1],PATHS[idx][1]]
    elif v in (5,6):
        done=i==33 or i==32 and t>=.58
        levels=PLANS[int(done)]
        valid=sim.reachable(levels)
        reveal=4 if done else 1+round(3*f(31)) if i>=31 else 1 if i==30 else int(2*f(29))-1
        mountain(levels,valid,reveal,v==5)
        flags=int(sim.map_ok(levels))
        step=reveal
        if v==5:
            p=stage(0,2)
            link(p,between(p,stage(2,3),f(27)),CORAL,.04)
        put(FLAG,(1.37,.58,1.68),(.5,.66,.29),GOLD)
        sled(stage(1,0))
        stats=[len(valid),sum((1,n) in valid for n in levels[1])]
    elif v in (7,8):
        pitch=63.
        focus=.12
        scale=184.
        if v==7:
            turn_back=sin(t*pi)**2 if i==38 else 0.
            for j in range(10):
                x=(j%5-2)*.86
                z=1.4-(j//5)*1.08
                y=.12
                if j==0 and i==38:
                    x,y,z=between((x,y,z),(0.,.67,-.99),turn_back)
                ticket(x,z,GOLD if j==0 and i>=37 else SKY,.70,y)
            step=round(3*f(39))
            for j,typ in enumerate(CANDIDATES[0][:step]):
                ticket((j-1)*1.05,-1.19,GOLD if typ==0 else SKY,.91)
            stats=[10,step]
        else:
            step=11+round((10000-11)*f(42))
            row=CANDIDATES[step-1]
            for j,typ in enumerate(row):
                ticket((j-1)*1.05,1.18,GOLD if typ==0 else SKY,.93)
            for k,rate in enumerate((.1, SEEN[step]/step)):
                x=(-1)**(k+1)*1.02
                height=rate*2.72
                put(PILE,(x,.1,-1.60+height/2),(1.36,.14,height),SKY if not k else GOLD)
            stats=[step,SEEN[step],row.count(0),int(0 in row)]
    elif v in (9,10):
        pitch=53.;scale=183.
        if v==9:
            with_cart=i==50
            with_stamp=i==51
            boxes,tickets,total=sim.load(with_cart,with_stamp)
            if i==51:
                load=[2+int(f(51)>=.33),2+int(f(51)>=.66)]
            else:
                shown=round(4*f(48)) if i<=49 else 4+round((total-4)*ease(t))
                load=[min(tickets,max(0,shown-k*tickets))for k in range(boxes)]
        else:
            load=[3,3,2+int(f(54)>=.48),2+int(f(55)>=.48)]
            if i==52:load=[3,3,2,2]
        for k,count in enumerate(load):
            x=(k-(len(load)-1)/2)*1.14
            put(CRATE,(x,0.,.98),(.82,.74,.74),WOOD if k<2 else SKY)
            for j in range(count):
                color=AMBER if j<2 else GOLD if k<2 else GREEN
                put(COUPON,(x,.05,.10-.62*j),(.78,.12,.43),color)
        step=sum(load)
        stats=load
    elif v in (11,12):
        pitch=55.;scale=182.
        fix=i>=65
        state=sim.Hand(1,'ride',0)
        n={57:0,58:round(f(58)),59:1+round(f(59)),62:round(2*f(62)),63:2,64:2+round(4*f(64)),65:round(2*f(65)),66:2}[i]
        for j in range(n):
            state=sim.play(state,int(not fix))
        ticket(-1.53,-.72,SKY if state.card=='ride' else GREEN,1.23)
        if state.fuel:put(FUEL,(-.07,.1,-.72),(.58,.71,.64),CORAL)
        for j in range(state.tickets):
            put(COUPON,(1.44,.1,-1.52+.60*j),(.88,.12,.40),GOLD)
        for x in [-2.,0.,2.]:put(PAD,(x,0.,1.23),(.85,.13,.72),SEA)
        link((-2.,.03,1.23),(2.,.03,1.23),GRAY,.07)
        sled((-1.88+min(3,state.tickets)*1.24,.11,1.23))
        step=n;flags=int(fix)
        stats=[int(state.card=='ride'),state.fuel,state.tickets]
    elif v==13:
        pitch=70.;scale=179.;focus=.17
        rates=sim.rates()
        split=i>=72
        rows=list(rates) if split else [[sum(col) for col in zip(*rates)]]
        for j,row in enumerate(rows):
            for k in range(2):
                wins,count=row[2*k:2*k+2]
                x=(k-.5)*1.85
                z=1.64-2.16*j if split else .95
                w=1.41*wins/count
                put(PILE,(x,.0,z),(1.41,.14,.54),DARK)
                put(PILE,(x-.705+w/2,.14,z),(w,.09,.50),GREEN if not k else AMBER)
                marks.extend([len(things)//9-2,round(100*wins/count)])
                stats.extend([wins,count])
        flags=int(split)
        step={67:0,68:1,69:1,70:2,71:3,72:4,73:5,74:6}[i]
    else:
        raise ValueError('Scene')
    return dict(id=i,tick=tick,view=v,progress=t,scale=scale,pitch=pitch,focus=focus,
                things=things,lines=lines,marks=marks,stats=stats,flags=flags,step=step)

def testposes():
    for i,last in TICKS.items():
        out=set(range(0,last+1,10))|{last//2}
        if i in (5,6,8,19,20,22,23,25,27,31,32,38,39,42,50,51,55,64,65,77,78,80):
            out.update(range(0,last+1,4))
        for t in sorted(out):yield pose(i,t)
