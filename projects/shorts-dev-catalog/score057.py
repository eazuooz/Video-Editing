"""Frame states for the Valheim landscape comparison and gradient diagram."""
from functools import lru_cache
from math import atan2
import slope057 as lab

SCENES = [tuple(range(a,b+1)) for a,b in
          ((4,8),(11,16),(19,25),(26,32),(33,39),(40,46),(49,52),(55,60))]
VIEWS = {i:v for v,seq in enumerate(SCENES,1) for i in seq}
GAME = set(range(1,63))-set(VIEWS)
ENDS = {seq[-1] for seq in SCENES}
TICKS = {i:48 for i in VIEWS}
TICKS.update({i:72 for i in (5,6,12,14,19,20,37,39,41,50,55,56,58,59)})
CLOCK = set()


def span(i):
    return 0,TICKS[i]


@lru_cache(None)
def geometry():
    terrain=lab.surfaces()
    arrows=lab.arrows()
    val=dict(row=lab.PROFILE_ROW, side=73)
    for name,surface in zip(('rough','hills'),terrain,strict=True):
        val[name]=[x for row in surface for x in row]
        val[name+'Cuts']=lab.shore(surface[lab.PROFILE_ROW])
    val['angles']=[atan2(arrows[x,y][1],arrows[x,y][0]) for y in range(7) for x in range(7)]
    return val


def ease(t):
    return t*t*(3-2*t)


def reading(cell,u,v):
    r=lab.inside(lab.DEMO,(cell,0),u,v)
    return dict(dots=list(r.dots),rows=list(r.rows),weights=list(r.weights),
                value=r.value,plain=sum(r.dots))


def pose(i,tick):
    if i not in VIEWS or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    t=tick/TICKS[i]
    v=VIEWS[i]
    u=ease(t)
    state=dict(view=v,id=i,tick=tick,t=t,u=u)
    if v in (1,7):
        # Pivot from a coloured plan to the surface, using y=72 as the front edge.
        rise={4:0,5:u,6:1,7:1,8:1}.get(i,0)
        tilt={5:.42*u,6:.42+.58*u,7:1,8:1}.get(i,0)
        sweep=0 if i==49 else t if i==50 else 1
        state.update(rise=rise,tilt=tilt,sweep=sweep)
    if v in (3,4,5,6):
        x=.5
        if i==37:x=.5-.25*u
        elif i==38:x=.25
        elif i==39:x=.25-.25*t
        elif i==40:x=.5
        elif i==41:x=.5+.5*u
        elif i>41:x=1.
        state.update(x=x,y=.5,left=reading(0,x,.5))
        if i>=42:state['right']=reading(1,0,.5)
    if v==8:
        # Intersections belong to the linearly interpolated triangles of row 17.
        a=t if i==58 else float(i>58)
        b=t if i==59 else float(i>59)
        state.update(rise=u if i==55 else 1,cut=0 if i==55 else u if i==56 else 1,
                     flood=0 if i<57 else u if i==57 else 1,
                     scanA=a,scanB=b,countA=sum(x<=a*72 for x in geometry()['roughCuts']),
                     countB=sum(x<=b*72 for x in geometry()['hillsCuts']))
    return state


def testposes():
    for i,d in TICKS.items():
        ticks={0,d//4,d//2,3*d//4,d}
        if d==72 or i in (7,16,22,27,30,35,38,43,45,51,57):
            ticks.update(range(0,d,6))
        for tick in sorted(ticks):
            yield pose(i,tick)
