"""144. Three computers, one sliding box. An original 60 Hz tabletop example.

Metres along +X. One impulse at IMPACT, no friction, an optical gate that
does not block the box, then a completely inelastic wall. The two predictors
disagree about the impulse, not the clock. A single timestamped reference
sample includes position AND velocity. The visible copies never produce
gameplay contacts. No game internals, live networking or engine calls.
"""
from fractions import Fraction as F

HZ = 60
END = 150
IMPACT = 12
SENT = 18
MASS = 1                 # kg
WIDTH = F(3,10)*2
GATE = F(23,10)          # compare the leading face to this X
WALL = F(83,10)
LIMIT = WALL-WIDTH/2
IMPULSES = {'A':6, 'B':2}  # N s, one estimate per computer
REFERENCE = 4
# Transit delay and visual correction duration, both in tick intervals.
CASES = {'snap':(12,0), 'blend':(12,24), 'late':(42,24), 'long':(42,48)}


def _tick(tick):
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a recording tick in 0..150')


def _settings(case):
    if type(case)!=str or case not in CASES:
        raise ValueError('Unknown box trial')
    delay,length=CASES[case]
    return SENT+delay,length


def _advance(x,vx,steps):
    """Integrate a free straight run, clamping to the exact wall contact."""
    pos=x+vx*F(steps,HZ)
    return (LIMIT,F(0)) if pos>=LIMIT else (pos,vx)


def _free(impulse,tick):
    if tick<IMPACT:
        return F(0),F(0)
    return _advance(F(0),F(impulse,MASS),tick-IMPACT)


def _received_target(tick):
    # The only information available to a receiver is the old sample and
    # known world geometry. Do not read the live reference to move a copy.
    x,vx=_free(REFERENCE,SENT)
    return _advance(x,vx,tick-SENT)


def _alpha(elapsed,length):
    if elapsed<0:
        return F(0)
    if elapsed>=length:   # includes zero-length snap at elapsed == 0
        return F(1)
    u=F(elapsed,length)
    return u*u*(3-2*u)


def _trace(impulse,tick,start,length):
    predicted,pvx=_free(impulse,tick)
    if tick<start:
        return predicted,pvx,predicted,F(0)
    current,vx=_received_target(tick)
    # Freeze only the signed POSITION gap at arrival. The trajectory itself
    # keeps moving. This is not velocity blending or a second force.
    gap=_free(impulse,start)[0]-_received_target(start)[0]
    offset=gap*(1-_alpha(tick-start,length))
    return current,vx,current+offset,offset


def _client(impulse,tick,start,length,truth):
    own,own_v=_free(impulse,tick)
    x,vx,shown,offset=_trace(impulse,tick,start,length)
    prior=_trace(impulse,tick-1,start,length)[2] if tick else None
    step=shown-prior if tick else None
    gap=_free(impulse,start)[0]-_received_target(start)[0] if tick>=start else None
    return dict(
        predictedX=float(own),predictedVx=float(own_v),
        simulationX=float(x),simulationVx=float(vx),
        displayX=float(shown),front=float(shown+WIDTH/2),
        displayStep=None if step is None else float(step),
        # A backward finite difference across two pictures, NOT collider vx.
        displayStepPerSecond=None if step is None else float(step*HZ),
        initialOffset=None if gap is None else float(gap),
        remainingOffset=float(offset),errorToReference=float(shown-truth),
        # Two different quantities at handoff. Both compare states at the
        # SAME tick, whereas displayStep includes motion from the prior tick.
        simulationCorrection=float(x-own) if tick==start else 0.,
        displayCorrection=float(shown-own) if tick==start else 0.,
        gateInPicture=shown+WIDTH/2>=GATE,
        wallInPicture=shown+WIDTH/2>=WALL)


def frame(case,tick):
    """One exposure. Impact, arrival and contact events are edge-triggered.

    Before arrival, predictedX is the active estimate. Afterwards it is an
    unused counterfactual. The analysis-only reference remains visible to the
    instructor. Neither receiver has a target or packet before delivery.
    """
    _tick(tick)
    start,length=_settings(case)
    x,vx=_free(REFERENCE,tick)
    previous=_free(REFERENCE,tick-1)[0]
    front=x+WIDTH/2
    packet=target=None
    if tick>=start:
        sx,sv=_free(REFERENCE,SENT)
        tx,tv=_received_target(tick)
        packet=dict(stamp=SENT,received=start,age=tick-SENT,x=float(sx),vx=float(sv))
        target=dict(x=float(tx),vx=float(tv),staleError=float(sx-tx))
    phase=('waiting' if tick<IMPACT else 'predicting' if tick<start else
           'blending' if tick<start+length else 'tracking')
    return dict(case=case,tick=tick,phase=phase,impact=tick==IMPACT,
                sent=tick==SENT,received=tick==start,finished=tick==start+length,
                blend=float(_alpha(tick-start,length)),packet=packet,target=target,
                reference=dict(x=float(x),vx=float(vx),front=float(front),
                               gateOn=front>=GATE,gateNow=previous+WIDTH/2<GATE<=front,
                               atWall=front>=WALL,wallNow=previous+WIDTH/2<WALL<=front),
                clients={key:_client(impulse,tick,start,length,x)
                         for key,impulse in IMPULSES.items()})


def _measure(rows,key,start,end):
    """Count transitions, so a duration of 24 has 25 endpoint-inclusive poses."""
    track=[r['clients'][key] for r in rows]
    def point(k):
        s=track[k]
        return dict(tick=k,reference=rows[k]['reference']['x'],display=s['displayX'],
                    error=s['errorToReference'],simulation=s['simulationX'])
    transitions=range(start,end+1)  # includes the handoff from start-1
    low=min(transitions,key=lambda k:track[k]['displayStep'])
    high=max(transitions,key=lambda k:abs(track[k]['displayStep']))
    reverse=[k for k in transitions if track[k]['displayStep']<0]
    first=track[start]
    middle=(start+end)//2
    # A folded path has a short segment travelling against the impulse.
    return dict(before=point(start-1),arrival=point(start),mid=point(middle),finish=point(end),
                initialOffset=first['initialOffset'],
                simulationCorrection=first['simulationCorrection'],
                displayCorrection=first['displayCorrection'],
                arrivalStep=first['displayStep'],finishStep=track[end]['displayStep'],
                maxAbsStep=abs(track[high]['displayStep']),maxAbsStepTick=high,
                minimumStep=track[low]['displayStep'],minimumStepTick=low,
                reverseSteps=len(reverse),
                retreatFrom=point(reverse[0]-1) if reverse else None,
                retreatTo=point(reverse[-1]) if reverse else None,
                retreatMetres=round(sum(-track[k]['displayStep'] for k in reverse),12),
                firstVisibleGate=next(k for k,s in enumerate(track) if s['gateInPicture']),
                visibleWall=next(k for k,s in enumerate(track) if s['wallInPicture']))


def summary(case):
    start,length=_settings(case)
    end=start+length
    rows=[frame(case,k) for k in range(END+1)]
    gate,=[r for r in rows if r['reference']['gateNow']]
    wall,=[r for r in rows if r['reference']['wallNow']]
    return dict(delay=start-SENT,arrival=start,intervals=length,finish=end,
                packet=rows[start]['packet'],targetOnArrival=rows[start]['target'],
                targetOnFinish=rows[end]['target'],
                gateTick=gate['tick'],wallTick=wall['tick'],
                gateDisplay={key:gate['clients'][key]['displayX'] for key in IMPULSES},
                clients={key:_measure(rows,key,start,end) for key in IMPULSES})


def report():
    return dict(hz=HZ,end=END,impact=IMPACT,massKg=MASS,width=float(WIDTH),
                impulses=dict(IMPULSES),referenceImpulse=REFERENCE,sent=SENT,
                gateX=float(GATE),wallX=float(WALL),stopCenterX=float(LIMIT),
                cases={name:summary(name) for name in CASES},
                assumptions=[
                    'Time is shared. Velocity after the one impulse stays constant until the wall.',
                    'The packet is sampled once and advanced by its age using known geometry.',
                    'An immediate simulation correction is separate from the optional visual offset.',
                    'Offset equals arrival prediction minus current target, scaled by 1 - smoothstep.',
                    'Position continuity does not imply a matched entry velocity.',
                    'Presentation speed is a frame difference, not the simulation velocity.',
                    'Only the reference triggers the optical gate and resolves wall contact.',
                    'Clock times describe this experiment, not a network benchmark.'
                ],measuredNetwork=False,gameInternals=False)
