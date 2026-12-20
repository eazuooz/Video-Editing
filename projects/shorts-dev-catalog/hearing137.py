"""A toy game hearing rule for two warehouse carts. X right, Z up on the plan,
Y height, metres and seconds. frame(case, tick) samples t=tick/60, including 0.

One wheel seam or one metal nut landing posts a point event. The game tests
the 4-neighbour floor path length once, at emission. The inspectable route is
a teaching aid. Only a successful test gives the guard a destination. No wave
propagation, audio mixing, sight, leakage, rolling noise or moving door is
simulated. This example makes no claim about another game's implementation.
"""
from collections import deque
from functools import lru_cache
from math import atan2, degrees, dist, isfinite, radians

HZ = 60
GUARD = (-3, 0)
SEAM = (3, 0)
DOOR = (0, 2)
LAYOUTS = ('clear', 'open', 'closed')
# Floor edges lie half a metre beyond the outermost cell centres.
X = range(-5, 6)
Z = range(-4, 5)
WALL_WIDTH = .2
RADIUS = .32       # circular clearance envelope enclosing the whole cart
WHEEL, TRACK = .08, .34
SPEED = {'quiet':1, 'walk':2, 'run':3}
REACH = {'quiet':4, 'walk':8, 'run':12, 'nut':8}
CASES = {f'{layout}-{mode}':(layout,mode) for layout in LAYOUTS for mode in REACH}
PASS = 60
BRAKE = 3           # delivery deceleration; all three finish at (3,-3)
REACT = 12          # a controller delay, not a sound travel time
TURN = 45           # 90 degree skid-steer pivot, ease in and out
CRUISE, ACCEL = 2, 4
THROW = (4, -2)
DIRECTION = (-.6, .8)
RELEASE = 30
LAND = RELEASE + HZ
REST = LAND + HZ
NUT_RADIUS = .08
GRAVITY = 9.8
LAUNCH_Y = NUT_RADIUS + .5
VY = 4.4
FLIGHT_SPEED = 5.
ROLL_SPEED = 2.


def _layout(layout):
    if layout not in LAYOUTS:
        raise ValueError('Unknown floor layout')


def _time(tick):
    if type(tick) is not int or tick < 0:
        raise ValueError('Expected nonnegative integer tick')


def _open(layout, p):
    x,z = p
    return x in X and z in Z and (layout=='clear' or x!=0 or (x,z)==DOOR and layout=='open')


def geometry(layout):
    """The physical barrier occupies these XZ rectangles [left,bottom,right,top]."""
    _layout(layout)
    l,b,r,t = X.start-.5,Z.start-.5,X.stop-.5,Z.stop-.5
    a,w = DOOR[1],WALL_WIDTH/2
    wall = [] if layout=='clear' else [[-w,b,w,a-.5],[-w,a+.5,w,t]]
    gate = [-w,a-.5,w,a+.5] if layout=='closed' else None
    return dict(floor=[l,b,r,t],cell=1,wall=wall,gate=gate,cartRadius=RADIUS,
                blocked=[[x,z] for x in X for z in Z if not _open(layout,(x,z))])


def _cell(layout, p):
    if (not isinstance(p,(tuple,list)) or len(p)!=2 or any(type(x)!=int for x in p)
            or not _open(layout,p)):
        raise ValueError('Expected a walkable cell centre')
    return tuple(p)


@lru_cache(maxsize=64)
def _path(layout, start, target):
    # BFS, unit edges. +Z first settles equal-length alternatives consistently.
    queue = deque([start])
    previous = {start:None}
    while queue:
        here = queue.popleft()
        if here == target:
            path = []
            while here is not None:
                path.append(here)
                here = previous[here]
            return tuple(reversed(path))
        x,z = here
        for cell in ((x,z+1),(x+1,z),(x,z-1),(x-1,z)):
            if cell not in previous and _open(layout,cell):
                previous[cell] = here
                queue.append(cell)
    return ()


def hear(layout, source, reach, listener=GUARD):
    """Use an inclusive range. A disconnected floor gives distance None at any reach."""
    _layout(layout)
    a,b = _cell(layout,listener),_cell(layout,source)
    if type(reach) not in (int,float) or not isfinite(reach) or reach < 0:
        raise ValueError('Invalid hearing budget')
    route = _path(layout,a,b)
    length = len(route)-1 if route else None
    return dict(source=b,range=reach,straight=dist(a,b),route=route,distance=length,
                heard=length is not None and length<=reach)


def _cart(p, yaw, travel, speed, phase, initial):
    # Zero yaw faces +Z. A positive pivot turns right, advancing the left wheel.
    turn = TRACK*radians(yaw-initial)/2
    return dict(x=p[0], z=p[1], yaw=yaw, travel=travel, speed=speed, phase=phase,
                leftRad=(travel+turn)/WHEEL, rightRad=(travel-turn)/WHEEL)


def delivery(mode,tick):
    """Each pass starts one second before the seam, already at its assigned speed."""
    _time(tick)
    if mode=='nut':
        yaw = degrees(atan2(*DIRECTION))
        return _cart(THROW,yaw,0.,0.,'parked',yaw)
    if mode not in SPEED:
        raise ValueError('Unknown drive mode')
    v = SPEED[mode]
    t = (tick-PASS)/HZ
    # A single constant braking acceleration, same stopping mark at all speeds.
    start = 3/v-v/(2*BRAKE)
    if tick < PASS+round(start*HZ):
        z,speed,phase = -v*t,v,'rolling'
    elif tick < PASS+round((start+v/BRAKE)*HZ):
        speed = v-BRAKE*(t-start)
        z,phase = -3+speed**2/(2*BRAKE),'braking'
    else:
        z,speed,phase = -3.,0.,'parked'
    return _cart((SEAM[0],z),180.,v-z,speed,phase,180.)


def nut(tick):
    """The thrown nut is approximated by a rolling circular rim.

    At first floor contact vertical velocity drops to zero and horizontal
    speed drops to 2 m/s. A 2 m/s² rolling deceleration stops it after 1 m.
    Pitch in radians is measured forward about the axle across the throw.
    """
    _time(tick)
    if tick < RELEASE:
        phase,along,y,v,vy,angle = 'held',0.,LAUNCH_Y,0.,0.,0.
    elif tick < LAND:
        t = (tick-RELEASE)/HZ
        phase,along,v = 'air',FLIGHT_SPEED*t,FLIGHT_SPEED
        y,vy = LAUNCH_Y+VY*t-GRAVITY*t*t/2,VY-GRAVITY*t
        angle = ROLL_SPEED*t/NUT_RADIUS
    else:
        t = min(tick-LAND,HZ)/HZ
        roll = ROLL_SPEED*(t-t*t/2)
        phase = 'rolling' if tick<REST else 'rest'
        along,y,v,vy = FLIGHT_SPEED+roll,NUT_RADIUS,ROLL_SPEED*(1-t),0.
        angle = (ROLL_SPEED+roll)/NUT_RADIUS
    dx,dz = DIRECTION
    return dict(x=THROW[0]+dx*along,y=y,z=THROW[1]+dz*along,vx=dx*v,vy=vy,vz=dz*v,
                phase=phase,radius=NUT_RADIUS,angle=angle,landedNow=tick==LAND)


def _case(case):
    if case not in CASES:
        raise ValueError('Unknown warehouse case')
    return CASES[case]


def _plan(case):
    layout,mode = _case(case)
    at = LAND if mode=='nut' else PASS
    obj = nut(at) if mode=='nut' else delivery(mode,at)
    x,z = obj['x'],obj['z']
    if (x,z)!=(round(x),round(z)):
        raise ValueError('Noise was not emitted on a cell centre')
    event = dict(tick=at,kind='landing' if mode=='nut' else 'seam',
                 **hear(layout,(round(x),round(z)),REACH[mode]))
    return layout,mode,event


def _legs(route):
    """Merge only collinear unit edges. Turns are made at rest on cell centres."""
    i = 0
    while i+1<len(route):
        x,z = route[i]
        dx,dz = route[i+1][0]-x,route[i+1][1]-z
        j = i+1
        while j+1<len(route) and route[j+1]==(route[j][0]+dx,route[j][1]+dz):
            j += 1
        yield (x,z),(dx,dz),j-i
        i = j


def _guard(event,tick):
    """Start and end each leg at rest. Never replace the destination with current XYZ."""
    start = event['tick']
    age = tick-start
    if age<0 or not event['heard']:
        return _cart(GUARD,90.,0.,0.,'idle',90.)
    if age<REACT:
        return _cart(GUARD,90.,0.,0.,'react',90.)
    age -= REACT
    yaw,total = 90.,0
    for p,(dx,dz),length in _legs(event['route']):
        target = degrees(atan2(dx,dz))
        delta = (target-yaw+180)%360-180
        turn = round(TURN*abs(delta)/90)
        if age < turn:
            a = age/turn
            return _cart(p,yaw+delta*a*a*(3-2*a),total,0.,'pivot',90.)
        age -= turn
        yaw += delta
        # A 1 m leg just reaches cruise halfway; longer legs have a plateau.
        ramp = CRUISE/ACCEL
        duration = length/CRUISE+ramp
        steps = round(duration*HZ)
        if age < steps:
            t = age/HZ
            if t<ramp:
                s,v,phase = ACCEL*t*t/2,ACCEL*t,'accelerate'
            elif t<duration-ramp:
                s,v,phase = CRUISE*(t-ramp/2),CRUISE,'cruise'
            else:
                u = duration-t
                s,v,phase = length-ACCEL*u*u/2,ACCEL*u,'brake'
            return _cart((p[0]+dx*s,p[1]+dz*s),yaw,total+s,v,phase,90.)
        age -= steps
        total += length
    return _cart(event['source'],yaw,total,0.,'arrived',90.)


def frame(case,tick):
    """Single exposure. event is a pulse; lastEvent is the historical teaching overlay."""
    _time(tick)
    layout,mode = _case(case)
    at = LAND if mode=='nut' else PASS
    last = _plan(case)[2] if tick>=at else None
    guard = _guard(last,tick) if last else _cart(GUARD,90.,0.,0.,'idle',90.)
    guard['target'] = last['source'] if last and last['heard'] else None
    return dict(tick=tick,case=case,layout=layout,mode=mode,guard=guard,delivery=delivery(mode,tick),
                nut=nut(tick) if mode=='nut' else None,
                event=last if tick==at else None,lastEvent=last)


def arrival(case):
    """First stopped frame at the event position. None means the guard never responds."""
    _,_,event = _plan(case)
    if not event['heard']:
        return None
    lo,hi = event['tick'],event['tick']+HZ
    while _guard(event,hi)['phase']!='arrived':
        hi += HZ
    while lo+1 < hi:
        mid = (lo+hi)//2
        if _guard(event,mid)['phase']=='arrived':
            hi = mid
        else:
            lo = mid
    return hi


def report():
    """Small JSON-compatible account of all comparisons, in ticks and metres."""
    trials = {}
    for case in CASES:
        _,mode,event = _plan(case)
        stop = arrival(case)
        last = max(stop or 0,REST if mode=='nut' else
                   PASS+round((3/SPEED[mode]+SPEED[mode]/(2*BRAKE))*HZ))
        state = frame(case,last)
        def point(obj):
            return [round(obj['x'],6),round(obj['z'],6)]
        trials[case] = dict(tick=event['tick'],source=list(event['source']),range=event['range'],
                            straight=event['straight'],distance=event['distance'],heard=event['heard'],
                            route=[list(p) for p in event['route']],arrival=stop,last=last,
                            guard=point(state['guard']),delivery=point(state['delivery']),
                            nut=point(state['nut']) if state['nut'] else None)
    return dict(hz=HZ,cellMetres=1,guard=list(GUARD),door=list(DOOR),deliverySpeeds=SPEED.copy(),
                controllerDelay=REACT,turn90=TURN,release=RELEASE,landing=LAND,rest=REST,
                throwFrom=list(THROW),throwDirection=list(DIRECTION),
                scope='Original game rule. One event, fixed floor, 4-way route, no acoustic simulation.',
                trials=trials)
