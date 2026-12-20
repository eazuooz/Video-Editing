"""140. An original magnetic inspection robot in a three-metre maintenance bay.

X points right from the wall, Y points up, and Z separates the two reels.
All distances are metres. The carriage has a passive guide with a rounded
corner. It advances only when a magnetic tip is fixed and its reel winds.
This is a small kinematic rig with a dynamic free tip, not a load rating.
"""
from copy import deepcopy
from functools import lru_cache
from math import cos, degrees, dist, pi, sin


HZ=60
WALL=0.
CEILING=3.
CLEARANCE=.30
TURN_RADIUS=.45
ORIGIN_Y=1.05
BEND=CEILING-CLEARANCE-TURN_RADIUS-ORIGIN_Y
EXIT=BEND+TURN_RADIUS*pi/2
STOP=(0.,.60,BEND,EXIT,EXIT+.60,EXIT+1.20,EXIT+1.80)
LEAD=.20
SPAN=1.
LANES=(-.20,.20)
GAP=.23
RADIUS=.10
MODULES=5
REACH=24
OVERLAP=6
PULL=36
RELEASE=REACH+OVERLAP
SETTLE=24
PERIOD=RELEASE+PULL+SETTLE
LAST=(len(STOP)-1)*PERIOD
CASES=('climb','gap','held','braked')
TEST=3
# Free magnet dynamics, per unit mass, world coordinates.
SPRING=180.
DRAG=5.
GRAVITY=9.81
SUBSTEPS=4
DT=1/(HZ*SUBSTEPS)


def rail(s):
    """Arc distance along the guide to (x,y,z) and heading from +X in degrees."""
    if s<=BEND:
        return [CLEARANCE,ORIGIN_Y+s,0.],90.
    if s>=EXIT:
        return [CLEARANCE+TURN_RADIUS+s-EXIT,CEILING-CLEARANCE,0.],0.
    angle=(s-BEND)/TURN_RADIUS
    return [CLEARANCE+TURN_RADIUS*(1-cos(angle)),
            CEILING-CLEARANCE-TURN_RADIUS*(1-sin(angle)),0.],90-degrees(angle)


def socket(s,arm):
    x,y,_=rail(s)[0]
    return [x,y,LANES[arm]]


def plate(step):
    """The pad is ahead of the stop position, on the inward-facing surface."""
    if type(step)!=int or not 0<=step<len(STOP):
        raise ValueError('Unknown plate')
    x,y,_=rail(STOP[step])[0]
    z=LANES[step%2]
    if step<TEST:
        return dict(id=step,arm=step%2,point=[WALL,y+LEAD,z],
                    normal=[1,0,0],surface='wall')
    return dict(id=step,arm=step%2,point=[x+LEAD,CEILING,z],
                normal=[0,-1,0],surface='ceiling')


def plates(case='climb'):
    if case not in CASES:
        raise ValueError('Unknown robot trial')
    return [plate(j) for j in range(len(STOP)) if case!='gap' or j!=TEST]


def contact(pads,start,tip,arm):
    """Only an actual pad on the correct channel, at the tip, can latch."""
    if dist(start,tip)>SPAN:
        return -1
    for p in pads:
        if p['arm']==arm and dist(p['point'],tip)<1e-9:
            return p['id']
    return -1


def ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)


def wind(step,elapsed):
    """Command a cable length. Solve the carriage coordinate from that length.

    The guide approaches this pad monotonically throughout the stroke.
    The final length is positive. The magnet always stays on the plate.
    """
    if (type(step)!=int or not 1<=step<len(STOP) or
            type(elapsed)!=int or not 0<=elapsed<=PULL):
        raise ValueError('Invalid winch interval')
    arm=step%2
    pad=plate(step)['point']
    a,b=STOP[step-1:step+1]
    first,last=dist(socket(a,arm),pad),dist(socket(b,arm),pad)
    if not 0<last<first<=SPAN:
        raise ValueError('Stroke outside reel travel')
    if elapsed in (0,PULL):
        return (a,first) if elapsed==0 else (b,last)
    length=first+(last-first)*ease(elapsed/PULL)
    for _ in range(48):
        mid=(a+b)/2
        if dist(socket(mid,arm),pad)>length:
            a=mid
        else:
            b=mid
    return (a+b)/2,length


def rest(start):
    """Static equilibrium of the free spring, including gravity."""
    return [start[0]+.08,start[1]-.05-GRAVITY/SPRING,start[2]]


def spring_step(point,velocity,start):
    """Semi-implicit Euler for one 60 Hz tick. The socket is the moving base."""
    pos=list(point)
    vel=list(velocity)
    eq=rest(start)
    for _ in range(SUBSTEPS):
        for i in (0,1):
            vel[i]+=(SPRING*(eq[i]-pos[i])-DRAG*vel[i])*DT
            pos[i]+=vel[i]*DT
        if pos[0]<WALL:
            pos[0]=WALL
            vel[0]=max(0.,vel[0])
        if pos[1]>CEILING:
            pos[1]=CEILING
            vel[1]=min(0.,vel[1])
    return pos,vel


def _arm(j,s,tip,velocity,fixed,mode,slack):
    origin=socket(s,j)
    length=dist(origin,tip)
    if length>SPAN+1e-9:
        raise ValueError('Reel overextended')
    equilibrium=rest(origin)
    # Straight while latched. A quadratic sag is visual slack only. The
    # simulated point mass is the free magnet, not the intermediate knots.
    sag=.08*min(1.,length/.30,(SPAN-length)/.16)*slack
    path=[]
    for k in range(7):
        f=k/6
        q=[a+f*(b-a) for a,b in zip(origin,tip)]
        q[1]-=4*sag*f*(1-f)
        path.append(q)
    path[-1]=list(tip)
    return dict(id=j,socket=origin,tip=list(tip),velocity=list(velocity),
                fixed=fixed,mode=mode,length=length,cable=path,equilibrium=equilibrium)


def _modules(coords):
    # Each flexible coupler responds to the preceding module's previous
    # position. Rail gap is distinct from the instantaneous straight length.
    out=[]
    for j,s in enumerate(coords):
        center,angle=rail(s)
        out.append(dict(id=j,s=s,center=center,heading=angle,
                        link=dist(center,out[-1]['center']) if j else 0.))
    return out


@lru_cache(maxsize=len(CASES))
def _simulate(case):
    pads=plates(case)
    coords=[-j*GAP for j in range(MODULES)]
    tips=[plate(0)['point'],rest(socket(0,1))]
    speed=[[0.,0.,0.],[0.,0.,0.]]
    free_since=[0,0]
    fixed=[0,-1]
    frames=[]
    aborted=''
    anchor=0
    for tick in range(LAST+1):
        step=min(1+tick//PERIOD,len(STOP)-1)
        t=tick-(step-1)*PERIOD
        j=step%2
        old=1-j
        target=plate(step)['point']
        events=[]
        if t==0 and not aborted:
            launch=tips[j].copy()
        if not aborted and t<=REACH:
            before=tips[j]
            f=ease(t/REACH)
            tips[j]=[a+(b-a)*f for a,b in zip(launch,target)] if t<REACH else target.copy()
            speed[j]=[(a-b)*HZ for a,b in zip(tips[j],before)]
            if t==REACH:
                speed[j]=[0.]*3
                fixed[j]=contact(pads,socket(coords[0],j),tips[j],j)
                if fixed[j]<0:
                    aborted='miss'
                    free_since[j]=tick
                    events.append('miss')
                else:
                    events.append('latch')
        if t==RELEASE and not aborted:
            if fixed[j]!=step or fixed[old]!=anchor:
                raise ValueError('Unsafe handoff')
            if case=='held' and step==TEST:
                aborted='locked'
                events.append('keepBoth')
            else:
                fixed[old]=-1
                free_since[old]=tick
                anchor=step
                events.append('release')
                if case=='braked' and step==TEST:
                    # Isolate the release from movement of the spring base.
                    aborted='braked'
                    events.append('brake')
        previous=coords.copy()
        command=None
        if not aborted and RELEASE<=t<=RELEASE+PULL:
            if fixed[j]!=step or fixed[old]!=-1:
                raise ValueError('Pull without exclusive support')
            coords[0],command=wind(step,t-RELEASE)
            if t==RELEASE+PULL:
                events.append('arrive')
        for k in range(1,MODULES):
            coords[k]=previous[k]+.5*(previous[k-1]-GAP-previous[k])
        arms=[]
        for k in range(2):
            if fixed[k]>=0:
                mode='pull' if command is not None and k==j else 'fixed'
            elif k==j and not aborted and t<REACH:
                mode='reach'
            else:
                mode='free'
                # A release or miss first shows the exact point of separation.
                if not (k==old and 'release' in events or k==j and 'miss' in events):
                    tips[k],speed[k]=spring_step(tips[k],speed[k],socket(coords[0],k))
            slack=0.
            if mode=='free':
                slack=ease((tick-free_since[k])/8)
            elif mode=='reach' and step>1:
                slack=1-ease(t/REACH)
            arms.append(_arm(k,coords[0],tips[k],speed[k],fixed[k],mode,slack))
        if aborted:
            stage=aborted
        elif t<REACH:
            stage='reach'
        elif t<RELEASE:
            stage='overlap'
        elif command is not None:
            stage='pull'
        else:
            stage='settle'
        supports=[k for k in range(2) if fixed[k]>=0]
        if not supports:
            raise ValueError('No supported carriage')
        frames.append(dict(tick=tick,case=case,step=min(step,TEST) if aborted else step,
                           stage=stage,events=events,anchor=anchor,supports=supports,
                           aim=plate(TEST)['point'] if aborted else target,command=command,
                           s=coords[0],modules=_modules(coords),arms=arms))
    return frames


def frame(case,tick):
    """A copy of a post-event pose. Tick 0 starts with A fixed and B reaching."""
    if type(tick)!=int or not 0<=tick<=LAST:
        raise ValueError('Outside the 60 Hz trial')
    return deepcopy(_simulate(case)[tick])


def timeline():
    return [dict(step=i+1,arm=(i+1)%2,reach=i*PERIOD,latch=i*PERIOD+REACH,
                 release=i*PERIOD+RELEASE,arrive=i*PERIOD+RELEASE+PULL)
            for i in range(len(STOP)-1)]


def report():
    full=_simulate('climb')
    moment=timeline()[TEST-1]
    def point(v):
        return [round(x,6) for x in v]
    def first(s):
        return [next(f['tick'] for f in full if f['modules'][i]['s']>s[i]+1e-8)
                for i in range(MODULES)]
    def pose_summary(f):
        return dict(centre=point(f['modules'][0]['center']),supports=f['supports'].copy(),
                    fixed=[a['fixed'] for a in f['arms']],stage=f['stage'])
    old=1-moment['arm']
    def offset(f):
        arm=f['arms'][old]
        return arm['tip'][0]-arm['equilibrium'][0]
    sample=full[moment['release']:moment['release']+PERIOD-RELEASE]
    maximum=max(sample,key=offset)
    stationary=_simulate('braked')
    turns=[]
    for tick in range(moment['release']+1,LAST):
        a,b,c=(offset(stationary[t]) for t in (tick-1,tick,tick+1))
        if (b-a)*(c-b)<0:
            turns.append([tick,round(b,6)])
        if len(turns)==3:
            break
    return dict(hz=HZ,lastTick=LAST,wallX=WALL,ceilingY=CEILING,clearance=CLEARANCE,
                radius=TURN_RADIUS,moduleRadius=RADIUS,restGap=GAP,moduleCount=MODULES,
                maximumReach=SPAN,overlapTicks=OVERLAP,events=timeline(),
                firstMotion=first([-i*GAP for i in range(MODULES)]),
                bending=first([BEND]*MODULES),
                allUnderCeiling=next(f['tick'] for f in full if f['modules'][-1]['s']>=EXIT),
                corner=dict(step=TEST,plate=point(plate(TEST)['point']),
                            startLength=round(wind(TEST,0)[1],6),endLength=round(wind(TEST,PULL)[1],6),
                            releasedArm=old,maximumXOffset=round(offset(maximum),6),peakTick=maximum['tick']),
                isolatedRelease=dict(equilibrium=point(stationary[moment['release']]['arms'][old]['equilibrium']),
                                     turnsTickOffsetX=turns),
                comparisons={case:{str(t):pose_summary(_simulate(case)[t]) for t in
                             (moment['latch'],moment['release'],moment['arrive'],LAST)} for case in CASES},
                dynamics=dict(spring=SPRING,drag=DRAG,gravity=GRAVITY,stepsPerTick=SUBSTEPS),
                assumptions=['Passive guide with telescoping rear links. Gravity on the free tip only.',
                             'An attached magnet is an ideal fixed constraint. The reel sets cable length.',
                             'Missing third plate and retained prior magnet both stop winding.',
                             'Braked releases A without winding B to isolate free oscillation.'],
                gameInternals=False)
