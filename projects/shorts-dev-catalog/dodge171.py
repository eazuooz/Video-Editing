"""Toy light gate. Discrete 60 Hz samples in centimetres, Y up.

A glowing torus orbits a hub. A sliding beacon carries two concentric
spheres. Moving the beacon, blocking contact and earning a return pulse
are different operations. These timings are local demonstration choices.
"""
from functools import lru_cache
from math import cos, hypot, radians, sin

FPS,END=60,120
Y=40
ORBIT,MAJOR,TUBE=300,100,20
BODY,HALO=40,60
SWEEP=(30,100)
PROTECT,BONUS,REPLY=18,5,24
FLIGHT=18
# Initial Z, dodge press, attack press. Only 'empty' removes the ring.
SETUPS={
    'idle':(435,None,None),
    'empty':(435,56,72),
    'near':(450,57,None),
    'ready':(435,56,None),
    'counter':(435,56,72),
    'early':(435,55,72),
    'late':(435,61,72),
    'before':(435,56,59),
    'last':(435,56,83),
    'expired':(435,56,84),
}
CASES=tuple(SETUPS)


def gaps(point,ring):
    """Signed sphere-to-torus gaps, including the hole and vertical separation."""
    x,y,z=point
    a,b,c=ring
    distance=hypot(hypot(x-a,z-c)-MAJOR,y-b)-TUBE
    return distance-BODY,distance-HALO


def _at(z,press,t):
    slide=0 if press is None else max(0,min(PROTECT,t-press))
    return [0,Y,z+2*slide]


def _orbit(t):
    angle=4*(t-64)
    a=radians(angle)
    return [ORBIT*sin(a),Y,ORBIT*cos(a)],angle


def _pulse(origin,age):
    # Cosmetic counter animation. A pulse reaches the hub, with no second
    # collision rule and no effect on the original sweep.
    u=age/FLIGHT
    return [0,round(Y+320*u*(1-u),4),round(origin[2]*(1-u),4)]


@lru_cache(maxsize=len(CASES))
def _run(case):
    z,dodge,tap=SETUPS[case]
    rows=[]
    first=award=fired=damage=None
    for t in range(END+1):
        pos=_at(z,dodge,t)
        age=t-dodge if dodge is not None and t>=dodge else None
        protect=age is not None and age<PROTECT
        window=age is not None and age<BONUS
        live=case!='empty' and SWEEP[0]<=t<SWEEP[1]
        ring,angle=_orbit(t)
        db,dh=gaps(pos,ring) if live else (None,None)
        body=live and db<=0
        halo=live and dh<=0
        # Score the first halo contact of this single sweep once. Repeated
        # overlap cannot extend the opportunity or reward a late dodge.
        if halo and first is None:
            first=t
            if window:
                award=t
        if body and not protect and damage is None:
            damage=t
        # A tap is evaluated after detection. There is no input buffer.
        allowed=award is not None and t<award+REPLY and fired is None
        if t==tap and allowed:
            fired=t
        remaining=award+REPLY-t if allowed and fired is None else 0
        bolt=None
        if fired is not None and t-fired<=FLIGHT:
            bolt=_pulse(_at(z,dodge,fired),t-fired)
        rows.append(dict(case=case,tick=t,beaconCm=pos,angle=angle if live else None,
                         ringCm=[round(v,6) for v in ring] if live else None,
                         bodyGapCm=round(db,4) if live else None,
                         haloGapCm=round(dh,4) if live else None,body=body,halo=halo,
                         dodgePress=t==dodge,age=age,protect=protect,bonusWindow=window,
                         blocked=body and protect,damageAt=damage,firstHalo=first,
                         awardedAt=award,canPress=allowed,attackPress=t==tap,
                         replyLeft=remaining,firedAt=fired,pulseCm=bolt))
    return tuple(rows)


def frame(case,tick):
    """Pose for an integer tick. canPress precedes the tap, replyLeft follows it."""
    if case not in CASES or type(tick) is not int or not 0<=tick<=END:
        raise ValueError('Unknown light gate or tick outside 0..120')
    return {k:v[:] if isinstance(v,list) else v for k,v in _run(case)[tick].items()}


def report():
    trials={}
    for name,(z,dodge,tap) in SETUPS.items():
        rows=_run(name)
        last=rows[-1]
        entry=last['firstHalo']
        trials[name]=dict(startCm=z,dodge=dodge,tap=tap,firstHalo=entry,
                          dodgeAge=rows[entry]['age'] if entry is not None else None,
                          minBodyGapCm=min((r['bodyGapCm'] for r in rows if r['ringCm']),default=None),
                          bodyTicks=[r['tick'] for r in rows if r['body']],
                          blockedTicks=sum(r['blocked'] for r in rows),damage=last['damageAt'],
                          award=last['awardedAt'],fired=last['firedAt'])
    return dict(fps=FPS,lastTick=END,bodyCm=BODY,haloCm=HALO,orbitCm=ORBIT,ringCm=MAJOR,
                tubeCm=TUBE,protectTicks=PROTECT,bonusTicks=BONUS,replyTicks=REPLY,
                trials=trials,scope='Toy ring. Sampled contacts only. No slow motion or game timing claims.')
