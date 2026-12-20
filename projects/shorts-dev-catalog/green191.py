"""Original greenhouse puzzle. Frames are end-of-tick samples, heights in mm.

A plate lands on a metal stand. A single heat pulse can light dry wood.
A rising heat signal can melt a tank of ice. A falling dose of water can
wet the plate and extinguish the flame. These are local toy rules, not a
simulation of combustion or a claim about any commercial game's code.
"""
from functools import lru_cache
from typing import NamedTuple


HZ,END=60,150
STAND,THICKNESS,LIFT=-100,100,196
TANK=1225
PULSE,RISE,THAW=24,12,30
LAMP_START=PULSE+RISE
MATCHED_RELEASE=LAMP_START+THAW-1


class Setup(NamedTuple):
    plate: str='wood'
    source: str='ice'
    pulse: int|None=PULSE
    lampTicks: int=0
    wet: bool=False


# Each setup supplies inputs only. No per-puzzle reaction or success script.
CASES={
    'contact':Setup(pulse=None),
    'chain':Setup(),
    'metal':Setup(plate='metal'),
    'wet':Setup(wet=True),
    'empty':Setup(source='empty'),
    'manual':Setup(source='water'),
    'short':Setup(pulse=None,lampTicks=THAW-1),
    'lamp':Setup(pulse=None,lampTicks=THAW),
    'metal_lamp':Setup(plate='metal',lampTicks=THAW),
    'early':Setup(pulse=94,lampTicks=THAW),
    'together':Setup(pulse=95,lampTicks=THAW),
}


def fall(ticks):
    """Round g*t^2/2 to mm once, with g=9.8 m/s². Do not integrate rounded steps."""
    if type(ticks)!=int or ticks<0:
        raise ValueError('Expected elapsed ticks')
    return (49*ticks*ticks+18)//36


@lru_cache(maxsize=len(CASES))
def _run(setup):
    wet=setup.wet
    lit=False
    seated=False
    source=setup.source
    dose=0
    released=None
    frames=[]
    for t in range(END+1):
        events=[]
        # A stop clips the motion of the plate, without changing its properties.
        bottom=max(STAND,STAND+LIFT-fall(t))
        top=bottom+THICKNESS
        if bottom==STAND and not seated:
            seated=True
            events.append('contact')

        # Each past flame sample feeds one band moving up one step per tick.
        # The tail continues travelling after the flame goes out.
        plume=[d for d in range(1,min(RISE,t)+1) if frames[t-d]['lit']]
        low=(plume[0]-1)*TANK//RISE if plume else None
        high=plume[-1]*TANK//RISE if plume else None
        lamp=LAMP_START<=t<LAMP_START+setup.lampTicks
        hot=lamp or high==TANK
        if lamp and t==LAMP_START:
            events.append('lamp')
        if high==TANK and frames[t-1]['high']!=TANK:
            events.append('rise')
        # One heated tick at most, even if the two sources overlap.
        if source=='ice' and hot:
            dose+=1
        melt=source=='ice' and dose==THAW
        tap=source=='water' and t==MATCHED_RELEASE
        if melt or tap:
            events.append('melt' if melt else 'pour')
            source='empty'
            released=t

        # Resolve water arrival before a simultaneous ignition pulse.
        drop=None
        if released is not None:
            drop=TANK-fall(t-released)
            if drop<=top:
                drop=released=None
                wet=True
                events.append('land')
                if lit:
                    lit=False
                    events.append('quench')
        pulse=t==setup.pulse
        if pulse:
            if seated and setup.plate=='wood' and not wet:
                lit=True
                events.append('light')
            else:
                events.append('blocked')

        frames.append(dict(tick=t,plate=setup.plate,bottom=bottom,top=top,seated=seated,
                           wet=wet,lit=lit,pulse=pulse,low=low,high=high,lamp=lamp,hot=hot,
                           source=source,dose=dose,drop=drop,events=tuple(events)))
    return frames


def frame(case,tick):
    """Return one independent JSON record. Null low/high/drop means absent."""
    if type(case)!=str or case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a greenhouse setup and an integer tick 0..150')
    row=_run(CASES[case])[tick]
    return dict(row,case=case,events=list(row['events']))


def report():
    outcomes={}
    for name,setup in CASES.items():
        samples=_run(setup)
        last=samples[-1]
        events={e:f['tick'] for f in samples for e in f['events'] if e!='contact'}
        outcomes[name]=dict(at=events,lit=last['lit'],wet=last['wet'],dose=last['dose'])
    return dict(hz=HZ,end=END,unit='mm',stand=STAND,lift=LIFT,thickness=THICKNESS,tank=TANK,
                contact=next(f['tick'] for f in _run(CASES['contact']) if f['seated']),
                pulse=PULSE,rise=RISE,threshold=THAW,lampStart=LAMP_START,outcomes=outcomes,
                scope='Toy switches. One dose, no drying, fuel depletion, heat loss or fluid solver.')
