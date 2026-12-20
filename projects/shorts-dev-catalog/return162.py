"""A three-lane yo-yo recall display. SI units, +Z away from a fixed hand.

All settings, the clock compression and the quartic curve are original
illustrations. The interview supplies the idea of speeding up trips predicted
to exceed 1.5 seconds, not a game formula or its tuned speeds. No string,
rotation or catch impulse is simulated. In the curve trial the speed profile
applies to depth; sideways motion adds speed without delaying the catch.
"""
from math import ceil, hypot, isfinite, sqrt

HZ,END=60,150
DISTANCES=(1.,5.,9.)
MODES=('constant','fixed','basic','boost','curve')
LIMIT=1.5
SPEED,ACCEL=4.,8.
RAMP=SPEED/ACCEL
RUNUP=.5*ACCEL*RAMP**2
HAND_Y=1.2
HAND_RADIUS,YOYO_RADIUS=.12,.08


def profile(mode,distance):
    """Planned timing and axial velocity immediately before the catch."""
    if mode not in MODES or type(distance) not in (int,float) or not isfinite(distance) or distance<0:
        raise ValueError('Unknown mode or invalid distance')
    d=float(distance)
    basic=sqrt(2*d/ACCEL) if d<=RUNUP else RAMP+(d-RUNUP)/SPEED
    faster=mode in ('boost','curve') and basic>LIMIT
    ratio=basic/LIMIT if faster else 1.
    if not d:
        seconds=arrival=0.
    elif mode=='constant':
        seconds,arrival=d/SPEED,SPEED
    elif mode=='fixed':
        seconds,arrival=LIMIT,d/LIMIT
    else:
        seconds=LIMIT if faster else basic
        arrival=min(SPEED,ACCEL*basic)*ratio
    return dict(mode=mode,distance=d,basicSeconds=basic,boosted=faster,timeScale=ratio,
                seconds=seconds,catchTick=ceil(seconds*HZ),arrivalSpeed=arrival,
                offset=min(.75,.25*d) if mode=='curve' else 0.)


def frame(mode,distance,tick):
    """Seekable 60 Hz state relative to one lane's hand at (0,HAND_Y,0).

    The first tick at or after arrival is held in hand. 'separated' means
    disjoint projected discs in an orthographic view from behind the hand.
    It is not a measurement of visibility in the game.
    """
    if type(tick)!=int or tick<0:
        raise ValueError('Expected a nonnegative integer tick')
    p=profile(mode,distance)
    d=p['distance']
    caught=tick>=p['catchTick']
    if caught:
        phase='caught'
        u,x,z,vx,vz=1.,0.,0.,0.,0.
    else:
        t=tick/HZ
        if mode in ('constant','fixed'):
            phase='cruise'
            speed=p['arrivalSpeed']
            travel=speed*t
        else:
            clock=t*p['timeScale']
            phase='accelerate' if clock<RAMP else 'cruise'
            travel=(.5*ACCEL*clock**2 if clock<RAMP else RUNUP+SPEED*(clock-RAMP))
            speed=min(SPEED,ACCEL*clock)*p['timeScale']
        u=min(1.,travel/d)
        x=p['offset']*16*u*u*(1-u)**2
        z=max(0.,d-travel)
        vx=p['offset']*32*u*(1-u)*(1-2*u)*speed/d
        vz=-speed
    return dict(mode=mode,distance=d,tick=tick,phase=phase,boosted=p['boosted'],progress=u,
                x=x,y=HAND_Y,z=z,vx=vx,vz=vz,speed=hypot(vx,vz),
                caught=caught,justCaught=tick==p['catchTick'],
                separated=not caught and abs(x)>HAND_RADIUS+YOYO_RADIUS)


def report():
    """Small JSON readout. The visibility count excludes the catch tick."""
    rows=[]
    for d in DISTANCES:
        flights={mode:profile(mode,d) for mode in MODES}
        clocks={k:p['catchTick'] for k,p in flights.items()}
        counts={k:sum(frame(k,d,t)['separated'] for t in range(clocks[k])) for k in ('boost','curve')}
        rows.append(dict(distance=d,seconds={k:p['seconds'] for k,p in flights.items()},catchTicks=clocks,
                         boosted=flights['boost']['boosted'],timeScale=flights['boost']['timeScale'],
                         peakOffset=flights['curve']['offset'],separatedTicks=counts))
    return dict(hz=HZ,end=END,limit=LIMIT,axialSpeed=SPEED,axialAcceleration=ACCEL,
                handRadius=HAND_RADIUS,yoYoRadius=YOYO_RADIUS,rows=rows)
