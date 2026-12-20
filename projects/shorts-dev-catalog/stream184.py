"""Episode 184. Fixed traffic, moving camera, independently scheduled buildings.

Metres, +Z along the main road. A tick is 1/60 s. The road and vehicles are
always present. Only the building sets are streamed. An explicit hold freezes
the study cart alone, without braking dynamics or an impact. Durations and
distances are authored examples, not measurements of any game or engine.
"""
from math import ceil
from typing import NamedTuple

HZ=60
BLOCK=30
COUNT=8
FOCUS=2
CROSS=BLOCK*FOCUS
END=120  # Route length in metres
LANE=3
LENGTH,WIDTH=3.2,1.6
CROSS_TICK=150
ONCOMING=26
STAGES=(('read',60),('unpack',30),('place',30))
COST=sum(length for _,length in STAGES)


class Run(NamedTuple):
    speed:int=20
    ahead:int=30
    sight:int=10
    stop:int=0
    wait:int=0
    whole:bool=False


RUNS={'slow':Run(speed=10),'fast':Run(),'far':Run(sight=20),
      'early':Run(ahead=60),'exact':Run(ahead=50),'wide':Run(ahead=60,sight=20),
      'pause':Run(stop=40,wait=60),'half':Run(stop=40,wait=30),
      'before':Run(stop=20,wait=60),'after':Run(stop=55,wait=60),
      'whole':Run(whole=True)}
CASES=tuple(RUNS)


def config(case):
    if case not in CASES:
        raise ValueError('Unknown route trial')
    return RUNS[case]


def arrival(case,z):
    """First tick at or past a coordinate. A hold at z starts on arrival."""
    r=config(case)
    if z>END:
        return None
    return max(0,ceil(z*HZ/r.speed))+(r.wait if z>r.stop else 0)


def duration(case):
    return arrival(case,END)


def cart(case,tick):
    r=config(case)
    if type(tick)!=int or not 0<=tick<=duration(case):
        raise ValueError('Expected an integer route tick')
    start=arrival(case,r.stop)
    elapsed=max(0,min(tick-start,r.wait))
    return dict(x=LANE,z=(tick-elapsed)*r.speed/HZ,
                holding=start<=tick<start+r.wait,held=elapsed)


def traffic(tick):
    """No speed input. Never spawn, steer, retime or stop a traffic car."""
    if type(tick)!=int or not 0<=tick<=duration('slow'):
        raise ValueError('Invalid traffic tick')
    lane=[dict(id=i,x=-LANE,z=5+10*i-10*tick/HZ) for i in range(ONCOMING)]
    cross=dict(id=ONCOMING,x=LANE+12*(tick-CROSS_TICK)/HZ,z=CROSS)
    return lane,cross


def movement(case,tick):
    r=config(case)
    c=cart(case,tick)
    lane,cross=traffic(tick)
    # Opposite lane only. Centres at the cart count as passed. The far
    # boundary is included, so a 10 m aperture sees exactly one at a time.
    delta=[(5+10*i)*HZ-10*tick-(tick-c['held'])*r.speed for i in range(ONCOMING)]
    visible=[i for i,d in enumerate(delta) if 0<d<=r.sight*HZ]
    passed=sum(d<=0 for d in delta)
    contact=(abs(cross['x']-c['x'])<=(LENGTH+WIDTH)/2 and
             abs(cross['z']-c['z'])<=(LENGTH+WIDTH)/2)
    return dict(cart=c,oncoming=lane,cross=cross,visibleCars=visible,passed=passed,
                collision=contact)


def schedule(case,index=FOCUS):
    """Each pipeline stage has its own slot. At least 90 ticks separate
    consecutive cold requests here, so no stage has to queue behind another.
    Buildings for the first two blocks are resident before motion begins.
    """
    r=config(case)
    if type(index)!=int or not 0<=index<COUNT:
        raise ValueError('Invalid block')
    z=index*BLOCK
    warm=r.whole or index<2
    request=0 if warm else arrival(case,z-r.ahead)
    ready=0 if warm else None if request is None else request+COST
    seen=arrival(case,z-r.sight)
    enter=arrival(case,z)
    release=None if r.whole else arrival(case,z+2*BLOCK)
    return dict(index=index,warm=warm,request=request,ready=ready,seen=seen,
                enter=enter,release=release)


def building(case,tick,index):
    b=schedule(case,index)
    if type(tick)!=int or not 0<=tick<=duration(case):
        raise ValueError('Invalid building tick')
    def reached(k):
        return b[k] is not None and tick>=b[k]
    if reached('release'):
        stage='released'
    elif not reached('request'):
        stage='idle'
    elif reached('ready'):
        stage='ready'
    else:
        remaining=tick-b['request']
        for stage,length in STAGES:
            if remaining<length:
                break
            remaining-=length
    visible=reached('seen') and (index+1)*BLOCK>cart(case,tick)['z']
    progress=1. if b['warm'] else 0. if b['request'] is None else min(1.,max(0.,(tick-b['request'])/COST))
    return dict(index=index,stage=stage,progress=progress,visible=visible,
                missing=visible and stage!='ready',slot=stage not in ('idle','released'))


def frame(case,tick):
    r=config(case)
    traffic_state=movement(case,tick)
    z=traffic_state['cart']['z']
    blocks=[building(case,tick,i) for i in range(COUNT)]
    return dict(case=case,tick=tick,seconds=tick/HZ,cruise=r.speed,
                speed=0 if traffic_state['cart']['holding'] else r.speed,sight=r.sight,
                visibleTo=z+r.sight,requestTo=None if r.whole else z+r.ahead,
                blocks=blocks,slots=sum(b['slot'] for b in blocks),**traffic_state)


def window(case):
    """Positive slack means ready before first visibility. Entry is separate."""
    b=schedule(case)
    return dict(request=b['request'],visible=b['seen'],ready=b['ready'],entry=b['enter'],
                budget=b['seen']-b['request'],slack=b['seen']-b['ready'],
                entrySlack=b['enter']-b['ready'])


def peak_slots(case):
    # One reserved slot per requested block, including work in progress.
    times=[schedule(case,i) for i in range(COUNT)]
    return max(sum(a['request'] is not None and a['request']<=t and
                   (a['release'] is None or t<a['release']) for a in times)
               for t in (b['request'] for b in times) if t is not None)


def report():
    def counts(case):
        q=movement(case,120)
        return dict(passed=q['passed'],inView=len(q['visibleCars']))
    return dict(hz=HZ,blocks=COUNT,blockMetres=BLOCK,focusZ=CROSS,workTicks=dict(STAGES),
                cost=COST,laneCars=ONCOMING,crossingCars=1,crossTick=CROSS_TICK,
                sampleTick=120,opposite={c:counts(c) for c in ('slow','fast','far')},
                speedMps=[config(c).speed for c in ('slow','fast')],
                peakSlots={c:peak_slots(c) for c in ('whole','fast','early')},
                engineMeasured=False,trafficTriggeredHold=False,
                stops={c:[r.stop,r.wait] for c,r in RUNS.items() if r.wait},
                ranges={c:[r.ahead,r.sight] for c,r in RUNS.items() if not r.wait and not r.whole},
                focus={c:window(c) for c in CASES if c!='whole'})
