"""A clockwork bird borrows a turtle's paddling action in a toy canal.

The staged examples are our own rules. A tick records state after events and
before integration over [tick,tick+1). Coordinates are integer centimetres.
"""
from functools import lru_cache
from typing import NamedTuple

FPS=60
START,STOP=30,150
CAST,RETRY=60,180
DURATION=60
END=240
PADDLE_STEP=5
# The actor's centre must still be on blue water when each stroke begins.
# The short channel ends exactly on a step boundary.
SHORE={'dry':0,'short':150}
CASES=('bird','turtle','button','shared','dry','short','late','wrong')


class Kit(NamedTuple):
    action: str
    paddle: bool


BIRD=Kit('flap',False)
TURTLE=Kit('crawl',False)
SWIM=Kit('ripple',True)
BUTTON=Kit('ripple',False)


@lru_cache(maxsize=len(CASES))
def _run(case):
    actor='turtle' if case=='turtle' else 'bird'
    native=TURTLE if actor=='turtle' else BIRD
    kit=native
    previous=None
    started=None
    x=0
    shore=SHORE.get(case,600)
    first=120 if case=='late' else CAST
    rows=[]
    for tick in range(END+1):
        # End the local mode before handling a new button press. In this
        # experiment expiry also ends any remaining ripple from that mode.
        changed=''
        cancelled=0
        if tick==STOP and previous is not None:
            if started is not None:
                cancelled=max(0,started+DURATION-tick)
            started=None
            kit=TURTLE if case=='wrong' else previous
            previous=None
            changed='restore'
        if tick==START and case!='bird':
            previous=kit
            kit=BUTTON if case=='button' else SWIM
            changed='borrow' if actor=='bird' else 'switch'
        if started is not None and tick==started+DURATION:
            started=None
        pressed=tick in (first,RETRY)
        if pressed:
            started=tick
        elapsed=tick-started if started is not None else 0
        active=started is not None
        ripple=active and kit.action=='ripple'
        wet=x<shore
        mode=previous is not None
        dx=y=0
        if ripple:
            if not kit.paddle:
                motion='missing'
            elif not wet:
                motion='dry'
            else:
                motion='paddle'
                dx=PADDLE_STEP
        elif active and kit.action=='flap':
            motion='flap'
            dx=2
            # A one-metre arc above the canal, zero at both endpoints.
            y=round(400*elapsed*(DURATION-elapsed)/DURATION**2)
        elif active and kit.action=='crawl':
            motion='crawl'
            dx=1
        else:
            motion='idle'
        rows.append(dict(case=case,tick=tick,actor=actor,native=native.action,
                         slot=kit.action,paddle=kit.paddle,changed=changed,
                         borrowed=mode and actor=='bird',modeLeft=STOP-tick if mode else 0,
                         pressed=pressed,elapsed=elapsed,actionLeft=DURATION-elapsed if active else 0,
                         cancelled=cancelled,ripple=ripple,waterEndCm=shore,wet=wet,
                         motion=motion,xCm=x,yCm=y,stepCm=dx))
        x+=dx
    return tuple(rows)


def frame(case,tick):
    if case not in CASES or type(tick) is not int or tick not in range(END+1):
        raise ValueError('Unknown canal case or tick outside 0..240')
    return _run(case)[tick].copy()


def report():
    trials={}
    for case in CASES:
        rows=_run(case)
        first=next(row for row in rows if row['pressed'])
        before=rows[:STOP]
        trials[case]=dict(actor=first['actor'],first=first['tick'],paddle=first['paddle'],
                          firstMotion=first['motion'],rippleTicks=sum(r['ripple'] for r in before),
                          paddleTicks=sum(r['motion']=='paddle' for r in before),
                          xAtStopCm=rows[STOP]['xCm'],cancelled=rows[STOP]['cancelled'],
                          slotAfter=rows[STOP]['slot'],secondMotion=rows[RETRY]['motion'],
                          secondHeightCm=max(r['yCm'] for r in rows[RETRY:]),
                          secondTravelCm=rows[END]['xCm']-rows[RETRY]['xCm'])
    return dict(fps=FPS,modeStart=START,modeStop=STOP,duration=DURATION,retry=RETRY,
                lastTick=END,paddleStepCm=PADDLE_STEP,trials=trials,
                scope='Toy canal. Water checked before each step. Expiry cancels the borrowed action.')
