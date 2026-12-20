"""Toy catch station, centimetres, 60 Hz. No game code or controller input.

A sphere drops vertically past a thin circular tray at Y=0. The observer is
in front (-Z), slightly above it. A second camera at +X looks across the tray.
The assist changes the scoring decision only. For a success we freeze the
display at the test point, keeping the real gap visible. freeBall always
contains the uninterrupted analytic drop.
"""
from math import ceil, hypot, isfinite, sqrt

HZ=60
BALL, TRAY, EXTRA=10,30,10
LIMIT=50
CROSS, END=30,37
START=120
SIN=.1
COS=sqrt(1-SIN*SIN)
# X,Y bounds and constant Z of a vertical opaque board in front of the tray.
PANEL=(-20,20,0,40,-110)
# Ball x,z, main camera, extra scoring rule, sight blocker, aim arrow, tray move.
CASES={
    'center':(0,0,'front',False,False,False,0),
    'edge':(0,40,'front',False,False,False,0),
    'strict':(0,45,'front',False,False,False,0),
    'arrow':(0,45,'front',False,False,True,0),
    'aimed':(0,45,'front',False,False,True,10),
    'help':(0,45,'front',True,False,False,0),
    'side':(0,45,'side',True,False,False,0),
    'far':(0,90,'front',True,False,False,0),
    'hidden':(0,45,'front',True,True,False,0),
    'lateral':(45,0,'side',True,False,False,0),
    'limit':(0,50,'front',True,False,False,0),
    'outside':(0,51,'front',True,False,False,0),
}


def _tick(tick,end):
    if type(tick)!=int or not 0<=tick<=end:
        raise ValueError('Frame index outside the demonstration')


def project(point,camera):
    """Orthographic image-plane units. Positive v is up, before pixel scaling."""
    x,y,z=point
    if camera=='front':
        return [x,COS*y+SIN*z]
    if camera=='side':
        return [z,COS*y-SIN*x]
    if camera=='top':
        return [x,z]
    raise ValueError('Unknown camera')


def _ellipse(u,v):
    """Nearest point on/in the projected tray, an ellipse of radii 30 and 3.

    The sphere's projected silhouette is a circle. Solve the monotone
    Lagrange multiplier equation for the nearest boundary on an exterior query.
    """
    a,b=TRAY,TRAY*SIN
    if (u/a)**2+(v/b)**2<=1:
        return u,v
    low,high=0.,a*hypot(u,v)
    for _ in range(56):
        t=(low+high)/2
        if (a*u/(a*a+t))**2+(b*v/(b*b+t))**2>1:
            low=t
        else:
            high=t
    return a*a*u/(a*a+high),b*b*v/(b*b+high)


def _blocked(point,camera,panel):
    # Ray from the ball centre towards the orthographic eye. No other
    # occluders or partial visibility threshold are part of this experiment.
    if not panel or camera!='front':
        return False
    x,y,z=point
    left,right,bottom,top,plane=PANEL
    if z<=plane:
        return False
    at=y+(z-plane)*SIN/COS
    return left<=x<=right and bottom<=at<=top


def inspect(ball,tray_z=0,camera='front',helped=False,panel=False):
    """Instantaneous geometry. Only frame() decides at a specific crossing."""
    if camera not in ('front','side') or not all(isfinite(v) for v in (*ball,tray_z)):
        raise ValueError('Use finite points with a front or side camera')
    x,y,z=ball
    dx,dz=x,z-tray_z
    distance=hypot(dx,dz)
    # Exact sphere-to-flat-disc gap, not a sphere-to-sphere approximation.
    gap=hypot(y,max(0,distance-TRAY))-BALL
    # Sweep the disc along world Z alone. Orthogonal X reach never changes.
    padded=hypot(dx,max(0,abs(dz)-EXTRA))
    assist_gap=hypot(y,max(0,padded-TRAY))-BALL
    p,q=project(ball,camera),project([0,0,tray_z],camera)
    u,v=p[0]-q[0],p[1]-q[1]
    a,b=_ellipse(u,v)
    screen_gap=hypot(u-a,v-b)-BALL
    overlap=screen_gap<=1e-9
    nearby=distance<=LIMIT
    clear=not _blocked(ball,camera,panel)
    contact=gap<=1e-9
    assisted=bool(helped and abs(y)<=1e-9 and not contact and overlap and nearby
                  and clear and assist_gap<=1e-9)
    return dict(distance=distance,gap=gap,depthGap=assist_gap,screenGap=screen_gap,
                ballUV=p,trayUV=q,nearestUV=[q[0]+a,q[1]+b],
                overlap=overlap,nearby=nearby,clear=clear,contact=contact,
                assisted=assisted,accepted=contact or assisted)


def _drop(t):
    return START*(1-(t/CROSS)**2)


def frame(case,tick):
    """One strike on first contact, or one decision at the tray plane.

    Aiming moves the tray before the sphere can reach it. Continuous contact
    is solved analytically, then reported on the first tick at or after impact.
    """
    _tick(tick,END)
    if case not in CASES:
        raise ValueError('Unknown catch trial')
    x,z,camera,helped,panel,arrow,move=CASES[case]
    u=min(1,tick/20)
    tray_z=move*u*u*(3-2*u)
    separation=max(0,hypot(x,z-move)-TRAY)
    height=sqrt(max(0,BALL**2-separation**2))
    at=CROSS*sqrt(1-height/START)
    decision=ceil(at)
    test=inspect([x,height,z],move,camera,helped,panel)
    hold=tick>=decision and test['accepted']
    free=[x,_drop(tick),z]
    ball=[x,height,z] if hold else free[:]
    state=inspect(ball,tray_z,camera,helped,panel)
    result=('contact' if test['contact'] else 'assist' if test['assisted'] else 'miss')
    # The separate top-down inset is invariant under a change of viewing side.
    return dict(case=case,tick=tick,camera=camera,tray=[0,0,tray_z],ball=ball,freeBall=free,
                topBall=[x,z],topTray=[0,tray_z],panel=list(PANEL) if panel else None,
                arrow=[[0,0,tray_z],[x,0,z]] if arrow else None,helpEnabled=helped,
                geometry=state,decisionTick=decision,decisionTimeTicks=at,
                event=result if tick==decision else None,result=result if tick>=decision else None,
                heldForReview=hold)


def trajectory(case):
    return [frame(case,t) for t in range(END+1)]


NEAR_GROUND=16
BUFFER=3
JUMP_END=96
MODES=('strict','early','buffer')


def jump(mode,tick,press=28):
    """One press, one launch at most. Height refers to the toy's lowest point.

    Early permission launches from the actual falling height, without snapping.
    The buffer holds the request until physical landing, including its expiry
    tick. These are alternatives, not two names for a single rule.
    """
    _tick(tick,JUMP_END)
    _tick(press,36)
    if mode not in MODES:
        raise ValueError('Unknown jump rule')
    launch=None
    if press>=CROSS:
        launch=press
    elif mode=='early' and _drop(press)<=NEAR_GROUND:
        launch=press
    elif mode=='buffer' and CROSS-press<=BUFFER:
        launch=CROSS
    pending=(mode=='buffer' and press<=tick<min(CROSS,press+BUFFER+1))
    active=launch is not None and tick>=launch
    # Same acceleration as the drop, opposite initial speed at takeoff.
    def arc(dt):
        return max(0,_drop(launch))+START*(2*dt/CROSS-(dt/CROSS)**2)
    if active:
        age=tick-launch
        h=max(0,arc(age))
        landed=age>0 and h==0 and arc(age-1)>0
        phase='ground' if h==0 and age else 'rising' if age<CROSS else 'apex' if age==CROSS else 'falling'
    else:
        h=max(0,_drop(tick))
        landed=False
        phase='falling' if tick<CROSS else 'ground'
    physical=landed or (tick==CROSS and (launch is None or launch>=CROSS))
    return dict(mode=mode,tick=tick,press=tick==press,pending=pending,touch=physical,
                launch=active and tick==launch,launchTick=launch if active else None,
                expired=mode=='buffer' and launch is None and tick==press+BUFFER+1,
                height=h,phase=phase,grounded=phase=='ground')


def report():
    shots={}
    for case in CASES:
        frames=trajectory(case)
        r,=[f for f in frames if f['event']]
        shots[case]=dict(tick=r['tick'],result=r['event'],ball=r['ball'],tray=r['tray'],
                         camera=r['camera'],arrow=r['arrow'],**r['geometry'])
    jumps={}
    for mode in MODES:
        run=[jump(mode,t) for t in range(JUMP_END+1)]
        jumps[mode]=dict(press=28,pressHeight=run[28]['height'],
                         takeoff=run[-1]['launchTick'],touches=[r['tick'] for r in run if r['touch']],
                         pending=[r['tick'] for r in run if r['pending']])
    return dict(hz=HZ,units='cm',radius=BALL,trayRadius=TRAY,depthAllowance=EXTRA,
                maxCenterDistance=LIMIT,planeTick=CROSS,end=END,cameraSin=SIN,
                projectedTrayRadii=[TRAY,TRAY*SIN],panel=list(PANEL),cases=shots,
                nearGround=NEAR_GROUND,bufferTicks=BUFFER,jumpEnd=JUMP_END,jumps=jumps,
                assumptions=[
                    'Orthographic camera, thin disc and vertical drop. Tangency counts.',
                    'Assist only scores at the tray plane. Contact does not depend on the camera.',
                    'Only Z receives extra reach. Range and a clear centre ray are also required.',
                    'The arrow is a top-view cue. Only the separate aimed trial moves the tray.',
                    'A success freezes its test pose. No contact response or bounce is simulated.',
                    'A single jump press is accepted early, queued, or rejected according to the mode.'
                ],gameInternals=False,measuredTime=False)
