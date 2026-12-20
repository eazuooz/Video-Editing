"""Festival drum timing bench. Independent poses in metres, +Y up, strike along +X.

A hinged beater approaches a finite circular drumhead. The prescribed arc
touches the disk at its turning point and never drives through it. Recoil,
light, confetti and camera are presentation curves, not material dynamics.
Labels for sounds are event times only. No effective force or subjective
weight is inferred. Everything except the two actors uses the display clock.
"""
from functools import lru_cache
from math import cos, sin, radians, hypot, pi

HZ,END=60,60
TURN,HOLD=24,4
BALL,ARM=.10,.88
RADIUS,DEPTH=.53,.46
SIDE,HEIGHT=.12,1.16
LIFT=.36
TARGET,AWARD=100,30
WAIT,FOLLOW=8,12
WIND,LAG=18,6
LIGHT=(1.,.65,.30)
# Short camera position offsets, metres in world space. Keep HUD fixed.
CAMERA=((.030,-.009,0.),(-.018,.006,0.),(.012,-.004,0.),
        (-.007,.003,0.),(.003,-.001,0.))
PAPERS,LIFE=8,15
LAYERS=('flash','stop','recoil','camera','trail','burst','sound')
# Named trials accumulate the effects in order. Also accept an explicit
# tuple of unique effects to compare any single feature with the bare rig.
TRIALS=('bare',*LAYERS[:-1],'full')
CASES=(*TRIALS,'miss','late')


def layers(case):
    if case in TRIALS:
        return LAYERS[:TRIALS.index(case)]
    if case in ('miss','late'):
        return LAYERS
    if type(case)==tuple and all(s in LAYERS for s in case) and len(case)==len(set(case)):
        return case
    raise ValueError('Unknown trial or duplicate effect')


def _arm(local,miss):
    # Accelerate to the disk. The authored return starts without extra delay.
    u=min(1.,max(0.,(local-TURN)/18))
    a=64*(1-(local/TURN)**2) if local<=TURN else 38*u*(2-u)
    pivot=[-BALL,LIFT,.70 if miss else SIDE]
    bulb=[pivot[0]-ARM*sin(radians(a)),pivot[1]+ARM*cos(radians(a)),pivot[2]]
    return pivot,bulb,a


def _drum(age):
    # Slide 10 cm away and pitch clockwise by 6 degrees at the peak.
    q=(0. if age<=0 or age>=24 else sin(pi*age/12) if age<=6
       else .5+.5*cos(pi*(age-6)/18))
    angle=-6*q
    c,s=cos(radians(angle)),sin(radians(angle))
    center=[DEPTH/2+.10*q,HEIGHT,0.]
    normal=[-c,-s,0.]
    face=[a+DEPTH/2*b for a,b in zip(center,normal)]
    return center,face,normal,angle


def nearest(bulb,face,normal):
    """Closest disk point, including its rim, and the bulb's surface gap."""
    delta=[u-v for u,v in zip(bulb,face)]
    axial=sum(d*n for d,n in zip(delta,normal))
    if axial<0:
        raise ValueError('The bench approaches only the front of the drum')
    plane=[d-axial*n for d,n in zip(delta,normal)]
    radius=hypot(*plane)
    scale=RADIUS/radius if radius>RADIUS else 1.
    spot=[a+b*scale for a,b in zip(face,plane)]
    return spot,hypot(axial,max(0.,radius-RADIUS))-BALL


@lru_cache(None)
def _contact(miss):
    # Search the free approach once. Repeated contact poses are not new hits.
    _,face,n,_=_drum(0)
    for t in range(TURN+1):
        _,p,_=_arm(t,miss)
        spot,gap=nearest(p,face,n)
        if gap<-1e-10:
            raise ArithmeticError('Beater penetrates before contact')
        if gap<=1e-10:
            return t,tuple(spot)
    return None,None


def schedule(case):
    """Single onsets on the display clock, never replayed by a local hold."""
    active=layers(case)
    hit,_=_contact(case=='miss')
    e={'whoosh':WIND} if 'sound' in active else {}
    if hit is None:
        return e
    e.update(hit=hit,award=hit)
    for key in ('flash','stop','camera','burst'):
        if key in active:
            e[key]=hit
    if 'sound' in active:
        e['drum']=hit+(LAG if case=='late' else 0)
    if 'trail' in active:
        e['follow']=hit+WAIT
    return e


def _papers(origin,age):
    if not 0<=age<LIFE:
        return []
    t=age/HZ
    result=[]
    for i in range(PAPERS):
        a=2*pi*i/PAPERS
        result.append([origin[0]-.09*t,origin[1]+(.47+2.25*cos(a))*t-4.905*t*t,
                       origin[2]+2.25*sin(a)*t])
    return result


def frame(case,tick):
    """One seekable display sample. 'events' are impulses, not held states.

    Object transforms and contact information are in world coordinates.
    Apply cameraOffset only to the viewer. Remaining points decrease once.
    Trail is the lagging edge of the same bar. A stopped tick repeats the
    previous actor pose, so held ticks are 25..28 and motion resumes on 29.
    """
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected integer display tick 0..60')
    active=layers(case)
    hit,spot=_contact(case=='miss')
    age=tick-hit if hit is not None else -1
    hold=HOLD if 'stop' in active else 0
    local=tick-min(hold,max(0,age))
    pivot,bulb,a=_arm(local,case=='miss')
    response=local-hit if age>=0 and 'recoil' in active else 0
    center,face,n,pitch=_drum(response)
    closest,gap=nearest(bulb,face,n)
    if gap<-1e-10:
        raise ArithmeticError('Invalid pose inside disk')
    events=[key for key,t in schedule(case).items() if t==tick]
    remaining=TARGET-AWARD if age>=0 else TARGET
    follow=min(1.,max(0.,(age-WAIT)/FOLLOW))
    trail=TARGET-AWARD*follow if 'trail' in active else float(remaining)
    light=LIGHT[age] if 'flash' in active and 0<=age<len(LIGHT) else 0.
    offset=CAMERA[age] if 'camera' in active and 0<=age<len(CAMERA) else (0.,0.,0.)
    paper=_papers(spot,age) if 'burst' in active else []
    return dict(tick=tick,local=local,held=0<age<=hold,pivot=pivot,bulb=bulb,armDeg=a,
                center=center,face=face,normal=n,pitchDeg=pitch,nearest=closest,gap=gap,
                touching=gap<=1e-10,origin=list(spot) if age>=0 else None,
                events=events,flash=light,cameraOffset=list(offset),clockDeg=tick*360/HZ,
                remaining=remaining,trail=trail,particles=paper,
                opacity=1-age/LIFE if paper else 0.)


def report():
    def at(case,key):
        return [i for i in range(END+1) if frame(case,i)[key]]
    hit=schedule('full')['hit']
    peak=hit+HOLD+6
    p=frame('full',peak)
    return dict(hz=HZ,end=END,contact=hit,origin=frame('full',hit)['origin'],
                inboundSpeed=round(2*radians(64)*ARM*HZ/TURN,6),
                touchTicks={c:at(c,'touching') for c in ('bare','full')},
                held=at('full','held'),extraMs=round(1000*HOLD/HZ,4),
                peakTick=peak,slideMm=round((p['center'][0]-DEPTH/2)*1000),pitchDeg=p['pitchDeg'],
                events=schedule('full'),flash=at('full','flash'),cameraMm=[round(x*1000) for x,y,z in CAMERA],
                burstCount=PAPERS,burstLast=hit+LIFE-1,
                remainingAndTrail={str(t):[frame('full',t)[k] for k in ('remaining','trail')]
                                   for t in (hit-1,hit,hit+WAIT,hit+WAIT+FOLLOW//2,hit+WAIT+FOLLOW)},
                lateSound=schedule('late')['drum'],lateGapMm=round(frame('late',hit+LAG)['gap']*1000,3),
                missEvents=schedule('miss'),
                missMinGapMm=round(min(frame('miss',t)['gap'] for t in range(END+1))*1000,3))
