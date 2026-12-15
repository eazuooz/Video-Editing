"""World coordinates for the 075 robot. One scene unit is one metre.
The score from planner075 is a cost, independent of distance and screen time.
"""
from math import atan2, degrees, hypot, isfinite
from functools import lru_cache
import planner075 as planner

WIDTH=2.45
FRONT=-1.
BACK=2.
SIDE=.39
REAR=1.30
GAP=.76
THICK=.12
BODY_RADIUS=.49  # conservative radius containing the entire moving base and parcel
HOME=(0.,-2.20)
BUTTON=(-3.68,SIDE)
DOCK=(0.,.14)
TRAY=(0.,1.04)
ARCHES=dict(front=(0.,FRONT),side=(-WIDTH,SIDE),rear=(REAR,BACK))
ROUTES={
    'front':(HOME,DOCK),
    'switch':(HOME,(-3.68,HOME[1]),BUTTON),
    'side':(BUTTON,(0.,SIDE),DOCK),
    'rear':(BUTTON,(-3.68,3.12),(REAR,3.12),(REAR,DOCK[1]),DOCK),
}
WALLS=(
    (-WIDTH,FRONT,-GAP,FRONT),(GAP,FRONT,WIDTH,FRONT),
    (-WIDTH,BACK,REAR-GAP,BACK),(REAR+GAP,BACK,WIDTH,BACK),
    (-WIDTH,FRONT,-WIDTH,SIDE-GAP),(-WIDTH,SIDE+GAP,-WIDTH,BACK),
    (WIDTH,FRONT,WIDTH,BACK))
WHEEL=.113

def ease(t):
    u=max(0.,min(1.,t))
    return u*u*(3-2*u)

def angle(a,b):
    return degrees(atan2(b[0]-a[0],b[1]-a[1]))

def shortest(a,b):
    return (b-a+180)%360-180

@lru_cache(None)
def itinerary(key):
    """Allocate separate turn and straight segments so corners cannot cut through a wall."""
    path=ROUTES[key]
    heading=0.;distance=0.
    spans=[]
    for a,b in zip(path,path[1:]):
        target=angle(a,b)
        delta=shortest(heading,target)
        if delta:
            spans.append((abs(delta)/160,a,a,heading,delta,distance,0.))
        length=hypot(b[0]-a[0],b[1]-a[1])
        spans.append((length,a,b,target,0.,distance,length))
        distance+=length
        heading=target
    if heading:
        spans.append((abs(heading)/160,path[-1],path[-1],heading,shortest(heading,0.),distance,0.))
    return tuple(spans)

def ride(key,t):
    if not isfinite(t) or not 0<=t<=1:raise ValueError(t)
    spans=itinerary(key)
    clock=t*sum(row[0] for row in spans)
    for duration,a,b,heading,delta,dist,length in spans:
        if clock<=duration:break
        clock-=duration
    u=min(1.,max(0.,clock/duration)) if t!=1 else 1.
    # Corners are turns in place. Both wheels travel together on a straight run.
    xy=tuple(x+(y-x)*u for x,y in zip(a,b))
    return xy,(heading+delta*ease(u))%360,dist+length*u

def squared_distance(x,z,wall):
    x0,z0,x1,z1=wall
    dx=max(x0-x,0.,x-x1)
    dz=max(z0-z,0.,z-z1)
    return dx*dx+dz*dz

def crosses(key,pt):
    gx,gz=ARCHES[key];x,z=pt
    dx,dz=abs(gx-x),abs(gz-z)
    if key=='side':dx,dz=dz,dx
    return dx<GAP and dz<=BODY_RADIUS+THICK/2

def validate_path(key,clearance,top):
    crossed=set()
    for frame in range(721):
        pt,_,_=ride(key,frame/720)
        if min(squared_distance(*pt,wall) for wall in WALLS)<(BODY_RADIUS+THICK/2)**2:
            raise ValueError(('wall',key,pt))
        for name in ARCHES:
            if crosses(name,pt):
                if top>clearance[name]:
                    raise ValueError(('closed',name,pt))
                crossed.add(name)
    return sorted(crossed)

@lru_cache(None)
def paths():
    """Use recorded planner events to choose the open gate. Reject hidden workarounds."""
    cases={}
    for name,w,acts in [
        ('clear',planner.Warehouse(unlocked=True),planner.ACTIONS),
        ('frontOnlyLocked',planner.Warehouse(shutter=190),planner.ACTIONS),
        ('detour',planner.Warehouse(),planner.ACTIONS),
        ('lower',planner.Warehouse(),planner.EXPANDED),
        ('belowLimit',planner.Warehouse(shutter=99),planner.EXPANDED)]:
        history=planner.deliver(w,acts)
        tape=[a for stage in history for a in stage['actions']]
        top=w.high
        clearance=dict(front=0,side=0,rear=220)
        current=HOME
        route=[]
        for event in tape:
            action=event['name']
            key=None
            if action=='open_front':
                if event['event']=='ok':clearance['front']=220
            elif action=='press':
                clearance['side']=w.shutter
                key='switch'
            elif action=='lower':
                top=w.low
            elif action in ('enter_front','enter_side','rear'):
                if event['event']!='ok':raise ValueError(event)
                key=action.removeprefix('enter_')
            elif action=='drop':
                assert current==DOCK
            else:raise ValueError(action)
            if key:
                target=ROUTES[key]
                assert target[0]==current
                crossed=validate_path(key,clearance,top)
                assert crossed==([] if key=='switch' else [key])
                current=target[-1]
                route.append(dict(route=key,entry=crossed,clearance=clearance.copy(),height=top,
                                  metres=round(ride(key,1.)[2],3)))
        assert tape[-1]['name']=='drop' and 'delivered' in tape[-1]['state']
        cases[name]=dict(forecast=[h['forecast']for h in history],final=tape[-1]['spent'],
                         route=route,events=[(a['name'],a['event']) for a in tape])
    return cases

def unload(t,low=False):
    # Lower the platform first, then slide the crate onto the pallet in front.
    if not 0<=t<=1:raise ValueError(t)
    start=.5 if low else 1.1
    height=start+(.32-start)*ease(t*2)
    z=DOCK[1]+(TRAY[1]-DOCK[1])*ease(t*2-1)
    return (0.,height,z)
