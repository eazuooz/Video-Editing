"""Original maze switch experiment, 60 Hz. SI distances below are integer mm.

A courier disc follows an orthogonal path. The centre crosses the marked
lines, the door retracts along +z, and a vertical viewing ray samples the
top surface of the scene. Only the diagnostic RGB codes are blended.
No commercial game's renderer or simulation is described by these rules.
"""
from functools import lru_cache
from typing import NamedTuple


HZ,END,SWITCH=60,240,150
FADE_START,FADE_END=120,180
CASES=('pixel','solid','cut','fade','drift')
SKIP=(61,90)  # inclusive. Intentionally omit 30 simulation updates in copy B.
STEP,RADIUS=30,240
HEAT,PLATE=90,450
TRAVEL,SLIDE=1800,120
CHIP=120
# World footprints (min x, min z, max x, max z). Open at the top for inspection.
WALLS=((-2820,-2820,-2700,2820),(2700,-2820,2820,2820),
       (-2700,-2820,2700,-2700),(-2700,2700,2700,2820),
       (-1020,-1020,2700,-900),(-2700,900,1140,1020),
       (0,-2700,120,-1950),(-120,1920,0,2700))
ROOF=((240,160,48),(48,208,224))


class State(NamedTuple):
    step: int
    x: int
    z: int
    hp: int
    latched: bool
    door: int


START=State(0,-1800,-1800,3,False,0)


def shutter(door):
    return (1200,door-900,1320,door+900)


def distance2(x,z,rect):
    a,b,c,d=rect
    return max(a-x,0,x-c)**2+max(b-z,0,z-d)**2


def advance(s):
    """Advance one control step. A plate latches before the slide starts."""
    door=min(TRAVEL,s.door+SLIDE) if s.latched else 0
    x,z=s.x,s.z
    if x<1800 and z==0:
        x+=STEP
    elif z<1800:
        z+=STEP
    if any(distance2(x,z,box)<RADIUS**2 for box in (*WALLS,shutter(door))):
        x,z=s.x,s.z
    hit=z==0 and s.x<HEAT<=x
    latched=s.latched or z==0 and s.x<PLATE<=x
    return State(s.step+1,x,z,s.hp-int(hit),latched,door)


@lru_cache(2)
def _run(lag):
    samples=[START]
    for t in range(1,END+1):
        hold=lag and SKIP[0]<=t<=SKIP[1]
        samples.append(samples[-1] if hold else advance(samples[-1]))
    return tuple(samples)


def _inputs(case,tick):
    if type(case)!=str or case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a maze trial and a tick from 0 to 240')
    a=_run(False)[tick]
    b=_run(True)[tick] if case=='drift' else a
    if case=='fade':
        amount=min(60,max(0,tick-FADE_START))
    elif case=='solid' or (case in ('drift','cut') and tick>=SWITCH):
        amount=60
    else:
        amount=0
    return a,b,amount


def mix(a,b,amount):
    """Blend RGB code values per channel with half-up rounding. Not light or HP."""
    if type(amount)!=int or not 0<=amount<=60:
        raise ValueError('Expected an integer sixtieth')
    if len(a)!=3 or len(b)!=3 or any(type(n)!=int or not 0<=n<=255 for n in (*a,*b)):
        raise ValueError('Expected two RGB codes')
    return [(x*(60-amount)+y*amount+30)//60 for x,y in zip(a,b)]


def _ray(s,solid,x,z):
    # Same camera sample in both styles. The pixel output point-samples
    # the centre of a coarse cell. These positions never feed back to the maze.
    if not solid:
        x,z=((n+CHIP//2)//CHIP*CHIP for n in (x,z))
    j=int(solid)
    def surface(name,height,colour):
        return dict(x=x,z=z,part=name,height=height,rgb=list(colour))
    if distance2(x,z,shutter(s.door))==0:
        return surface('door',720,((208,80,128),(160,80,184))[j])
    if any(distance2(x,z,box)==0 for box in WALLS):
        return surface('wall',720,((82,64,124),(86,122,150))[j])
    dx,dz=x-s.x,z-s.z
    d2=dx*dx+dz*dz
    if solid and d2<=RADIUS**2:
        if d2<=144**2:
            return surface('roof',480,ROOF[1])
        return surface('rim',280,(18,108,140))
    if not solid and max(abs(dx),abs(dz))<=210:
        return surface('roof',480,ROOF[0])
    if abs(z)<=660:
        if abs(x-HEAT)<=90:
            return surface('heat',0,(252,76,64))
        if abs(x-PLATE)<=90:
            return surface('plate',0,(64,228,116) if s.latched else (224,208,92))
    return surface('floor',0,((44,36,84),(48,72,82))[j])


def probe(case,tick,x,z):
    """Compare both outputs at the same screen ray, including the hidden one."""
    if type(x)!=int or type(z)!=int or max(abs(x),abs(z))>2820:
        raise ValueError('Expected a screen sample inside the maze')
    a,b,w=_inputs(case,tick)
    pixel,solid=_ray(a,False,x,z),_ray(b,True,x,z)
    return dict(x=x,z=z,pixel=pixel,solid=solid,rgb=mix(pixel['rgb'],solid['rgb'],w))


def frame(case,tick):
    """Read one sample without advancing either simulation by drawing it.

    The exact input state of each output is retained. A fade never creates
    an intermediate physical state. During drift the active view jumps to B.
    The centre probe stays over A to measure what changed on the same ray.
    """
    a,b,w=_inputs(case,tick)
    active=b if w==60 else a
    return dict(case=case,tick=tick,weight60=w,pixel=a._asdict(),solid=b._asdict(),
                shown=active._asdict(),centre=probe(case,tick,a.x,a.z))


def report():
    def switch(case):
        return [frame(case,t)['shown'] for t in (SWITCH-1,SWITCH)]
    states=_run(False)
    return dict(hz=HZ,end=END,unit='mm',step=STEP,chip=CHIP,switchTick=SWITCH,
                damageTick=next(s.step for s in states if s.hp<3),
                plateTick=next(s.step for s in states if s.latched),
                openTick=next(s.step for s in states if s.door==TRAVEL),
                checkpoints=[states[t]._asdict() for t in (0,60,120,150,180,240)],
                cut=switch('cut'),drift=switch('drift'),skipped=list(SKIP),
                fade=[dict(tick=t,weight60=t-FADE_START,rgb=frame('fade',t)['centre']['rgb'])
                      for t in range(FADE_START,FADE_END+1,15)],
                matching=sum(all(frame(k,t)['shown']==s._asdict() for k in CASES[:-1])
                             for t,s in enumerate(states)),
                scope='Original maze. Deliberate update loss in drift only. RGB code mix on the same ray.')
