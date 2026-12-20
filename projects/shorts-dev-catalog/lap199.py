"""Toy race replay. Integer millimetres, +z forward, +x right, source at 60 Hz.

The saved tape contains an initial state, a track/rules identifier, a tick
rate and ordered input edges. These toy rules make no claims about any
commercial game. Some replay systems also store state snapshots.
"""
from functools import lru_cache
import json
from struct import pack,unpack


HZ,END=60,210
FORWARD,MAX_SIDE,ACCEL=3000,1200,7200  # mm/s, mm/s, mm/s²
GATE,RAIL=6000,1200
RULES='split-track-v1'
START=(0,0,0)  # x, z and lateral speed
EDGES=((30,'L',True),(60,'L',False),
       (75,'L',True),(75,'R',True),(105,'L',False),(105,'R',False))
CASES=('original','replay','offset','slow','reverse')


def tape():
    """JSON transport record. List order breaks ties at the same tick."""
    return json.dumps(dict(rules=RULES,hz=HZ,start=START,events=EDGES),separators=(',',':'))


def route(x):
    return 'left' if x<0 else 'right'


def _run(start,hz,events):
    # The two allowed rates divide all speed and acceleration increments.
    # Each state is at the boundary before the next motion step, after input.
    if hz not in (30,60) or type(hz)!=int:
        raise ValueError('Unsupported simulation clock')
    x,z,vx=start
    held=[]
    lane=''
    gateX=None
    rows=[]
    for n in range(END*hz//HZ+1):
        keys=[]
        for stamp,key,down in events:
            if stamp==n:
                if down:
                    held.append(key)
                else:
                    held.remove(key)
                keys.append(key+('+' if down else '-'))
        # Steering keys obey latest press while manual. A track switch takes
        # over at 6 m. The switch, not arithmetic alone, amplifies a small error.
        intent=held[-1] if held else ''
        steer=(1 if lane=='right' else -1) if lane else {'L':-1,'R':1,'':0}[intent]
        rows.append(dict(step=n,hz=hz,x=x,z=z,vx=vx,events=tuple(keys),held=tuple(held),
                         steer=steer,lane=lane,gateX=gateX))
        vx+=max(-ACCEL//hz,min(ACCEL//hz,steer*MAX_SIDE-vx))
        if vx%hz:
            raise ArithmeticError('Motion needs submillimetre handling')
        x+=vx//hz
        z+=FORWARD//hz
        if not lane and z>=GATE:
            gateX=x
            lane=route(x)
        if lane and abs(x)>=RAIL:
            x=RAIL if lane=='right' else -RAIL
            vx=0
    return rows


@lru_cache(maxsize=len(CASES))
def _samples(case):
    if case=='original':
        return _run(START,HZ,EDGES)
    saved=json.loads(tape())
    if saved['rules']!=RULES:
        raise ValueError('Mismatched track or motion rules')
    if case=='offset':
        saved['start'][0]=-1
    if case=='slow':
        saved['hz']=30  # intentionally wrong: no conversion of input indices
    if case=='reverse':
        edges=saved['events']
        edges[2],edges[3]=edges[3],edges[2]
    return _run(saved['start'],saved['hz'],saved['events'])


def frame(case,tick):
    """Seek by common 60 Hz presentation time. A 30 Hz state holds for two samples."""
    if type(case)!=str or case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a trial and an integer time 0..210')
    samples=_samples(case)
    f=samples[tick*samples[0]['hz']//HZ]
    return dict(f,tick=tick,events=list(f['events']),held=list(f['held']))


def project(f,view):
    """Illustrative orthographic camera coordinates in metres, right/up.

    The tilted view looks down the track from the side. Neither camera
    participates in the update or changes any saved state.
    """
    x,z=f['x']/1000,f['z']/1000
    if view=='top':
        return [x,z]
    if view=='stand':
        return [.6*x+.8*z,.6*(.6*z-.8*x)]
    raise ValueError('Expected top or stand')


def rounding():
    """Round each operand and each sum to IEEE 754 single precision."""
    def f32(x):
        return unpack('<f',pack('<f',x))[0]
    a,b,c=map(f32,(.1,.2,-.3))
    first=f32(f32(a+b)+c)
    second=f32(a+f32(b+c))
    mm=[(100+200)-300,100+(200-300)]
    return dict(operandsMetres=[.1,.2,-.3],float32=[first,second],
                sensor=[route(first),route(second)],integerMM=mm)


def report():
    gate=GATE*HZ//FORWARD
    trials={}
    fields=('x','z','vx','lane')
    for case in CASES:
        f=frame(case,gate)
        diff=next((t for t in range(END+1)
                   if any(frame(case,t)[k]!=frame('original',t)[k] for k in fields)),None)
        shared=next((t for t in range(0,END+1,HZ//f['hz'])
                     if frame(case,t)['x']!=frame('original',t)['x']),None)
        trials[case]=dict(hz=f['hz'],firstMotionDifference=diff,firstSharedLateral=shared,gateStep=f['step'],
                          gateX=f['gateX'],lane=f['lane'],finishX=frame(case,END)['x'])
    return dict(hz=HZ,end=END,unit='mm',gate=GATE,gateTick=gate,rail=RAIL,
                record=json.loads(tape()),matchingStates=sum(frame('original',t)==frame('replay',t)
                for t in range(END+1)),trials=trials,rounding=rounding(),
                scope='Toy switch. Fixed inputs, rules and clock. Exact integer steps only here. Snapshots also possible.')
