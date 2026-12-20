"""125. An independent six-legged inspection robot, in centimetres and degrees.

+X is travel, +Y up, +Z left. Feet are point contacts. The tripod schedule is a
placement rule for animation, not a balance, dynamics or collision simulation.
"""
from math import acos, atan2, cos, degrees, dist, hypot, isfinite, sin, sqrt

HZ = 60
CM_PER_TICK = .5
TRIGGER = 12
STRIDE = 24
SWING = 16
CLEARANCE = 12
EDGE, HEIGHT = 66, 8
UPPER, LOWER = 30, 40
HIP_Y, HIP_Z, FOOT_Z = 40, 16, 46
ROWS = {'F':48, 'M':0, 'R':-48}
TRIPODS = {'A':['LF','RM','LR'], 'B':['RF','LM','RR']}


def _point(p):
    if not isinstance(p,(tuple,list)) or len(p)!=3 or not all(
            type(v) in (float,int) and isfinite(v) for v in p):
        raise ValueError('Expected a finite 3-D point')
    return list(p)


def solve(hip, target):
    """Use the high-knee branch. Keep both requested and attainable endpoints.

    Yaw is measured from +X towards +Z. Pitch is above the horizontal in that
    plane. kneeDegrees is the interior angle, with a straight leg at 180.
    """
    hip,target = _point(hip),_point(target)
    dx,dy,dz = (b-a for a,b in zip(hip,target))
    length = hypot(dx,dy,dz)
    if not isfinite(length) or length==0:
        raise ValueError('Need a nonzero direction for the leg')
    a,b = UPPER,LOWER
    reach = min(a+b,max(abs(a-b),length))
    reachable = length==reach
    foot = target.copy() if reachable else [h+v*reach/length for h,v in zip(hip,(dx,dy,dz))]
    planar = hypot(dx,dz)
    yaw = atan2(dz,dx) if planar else 0.
    def angle(c):
        return acos(max(-1.,min(1.,c)))
    knee_angle = angle((a*a+b*b-reach*reach)/(2*a*b))
    pitch = atan2(dy,planar)+angle((a*a+reach*reach-b*b)/(2*a*reach))
    knee = [hip[0]+a*cos(pitch)*cos(yaw), hip[1]+a*sin(pitch), hip[2]+a*cos(pitch)*sin(yaw)]
    return dict(hip=hip,knee=knee,foot=foot,target=target,requested=length,used=reach,
                reachable=reachable,miss=abs(length-reach),yawDegrees=degrees(yaw),
                pitchDegrees=degrees(pitch),kneeDegrees=degrees(knee_angle))


def _ease(t):
    u = min(1.,max(0.,t))
    return u*u*(3-2*u)


def ground(x, raised):
    return HEIGHT if raised and x>=EDGE else 0


def _move(start,end,age):
    # The toe rises during the first quarter, travels above both surfaces,
    # then descends in place. Position and velocity agree at the joins.
    t = age/SWING
    top = max(start[1],end[1])+CLEARANCE
    x = start[0]+(end[0]-start[0])*_ease(2*t-.5)
    y = start[1]+(top-start[1])*_ease(4*t)-(top-end[1])*_ease(4*t-3)
    return [x,y,start[2]]


def _leg(name,group,x,raised):
    side = 1 if name[0]=='L' else -1
    row = ROWS[name[1]]
    hip = [x+row,HIP_Y,side*HIP_Z]
    # B starts half a stride ahead. Only lag *behind* the hip triggers
    # a new placement. At constant speed the last threshold crossing can
    # be found directly, so a camera can seek to any tick in any order.
    initial = 0 if group=='A' else STRIDE//2
    count = max(0,1+int((x-initial-TRIGGER)//STRIDE))
    last = initial+max(0,count-1)*STRIDE
    launch = int((last+TRIGGER)/CM_PER_TICK) if count else None
    age = x/CM_PER_TICK-launch if count else -1
    def anchor(offset):
        return [row+offset,ground(row+offset,raised),side*FOOT_Z]
    start = anchor(last)
    end = anchor(initial+count*STRIDE)
    phase = 'launch' if age==0 else 'swing' if 0<age<SWING else 'land' if age==SWING else 'stance'
    toe = _move(start,end,age) if phase=='swing' else start if phase=='launch' else end
    leg = solve(hip,toe)
    if not leg['reachable']:
        raise ValueError('A planned foothold is outside the working volume')
    return dict(**leg,group=group,phase=phase,contact=phase!='swing',launch=launch,
                lag=hip[0]-toe[0],start=start,goal=end,gap=toe[1]-ground(toe[0],raised))


def state(tick, *, raised=False):
    """Seek to a model tick. Both launch and landing are on the ground."""
    if type(tick)!=int or tick<0 or type(raised)!=bool:
        raise ValueError('Use a nonnegative integer tick and a Boolean terrain switch')
    x = tick*CM_PER_TICK
    legs = {name:_leg(name,group,x,raised) for group,names in TRIPODS.items() for name in names}
    contacts = [name for name,leg in legs.items() if leg['contact']]
    return dict(tick=tick,raised=raised,body=[x,HIP_Y,0],legs=legs,contacts=contacts)


def comparison(tick):
    """First 12 cm on flat ground. Carrying the initial pose moves the toe."""
    if type(tick)!=int or not 0<=tick<=TRIGGER/CM_PER_TICK:
        raise ValueError('Compare only the initial planted interval')
    original = state(0)['legs']['LF']
    locked = state(tick)['legs']['LF']
    delta = locked['hip'][0]-original['hip'][0]
    def carry(point):
        x,y,z = original[point]
        return [x+delta,y,z]
    frozen = {name:carry(name) for name in ('hip','knee','foot')}
    return dict(tick=tick,bodyTravel=delta,frozen=frozen,locked=locked,
                frozenSlip=dist(original['foot'],frozen['foot']),lockedSlip=dist(original['foot'],locked['foot']))


def report():
    """Small narration and pilot fixtures. Full geometry is available via state()."""
    trigger = int(TRIGGER/CM_PER_TICK)
    first = comparison(trigger)
    flight = [state(t,raised=True)['legs']['LF'] for t in (trigger,trigger+SWING//2,trigger+SWING)]
    start,apex,end = [p['foot'] for p in flight]
    f = (EDGE-start[0])/(end[0]-start[0])
    direct = start[1]+f*(end[1]-start[1])
    neutral = state(0)['legs']['LF']
    # A target on the same floor, farther to the left, on an 80 cm radius.
    far = solve(neutral['hip'],[ROWS['F'],0,HIP_Z+sqrt(80**2-HIP_Y**2)])
    events = []
    for tick in (0,trigger-1,trigger,trigger+SWING//2,trigger+SWING,
                 2*trigger,2*trigger+SWING//2,2*trigger+SWING,3*trigger):
        pose = state(tick)
        a,b = (pose['legs'][p] for p in ('LF','RF'))
        events.append(dict(tick=tick,bodyX=pose['body'][0],contacts=len(pose['contacts']),
                           A=a['phase'],B=b['phase'],leftFront=a['foot'],lag=a['lag']))
    return dict(units='cm, degrees',hz=HZ,cmPerTick=CM_PER_TICK,trigger=TRIGGER,stride=STRIDE,
                swingTicks=SWING,tripods={k:v.copy() for k,v in TRIPODS.items()},cycle=events,
                comparison={k:first[k] for k in ('bodyTravel','frozenSlip','lockedSlip')},
                step=dict(edgeX=EDGE,height=HEIGHT,start=start,apex=apex,end=end,
                          straightAtEdge=direct,straightShort=HEIGHT-direct,clearance=apex[1]-HEIGHT),
                triangle=dict(upper=UPPER,lower=LOWER,distance=neutral['requested'],kneeDegrees=neutral['kneeDegrees']),
                limit={k:far[k] for k in ('hip','target','foot','requested','used','reachable','miss')},
                scope='Example point contacts and kinematics. No dynamics or game measurements.')
