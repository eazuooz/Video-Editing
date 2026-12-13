"""A 48 kHz reference clock drives a 60 fps model, not the game's own clock."""
from music037 import BEAT, BAR, CROSS, FRAME, RATE

slots = {7:'layers',17:'immediate',20:'nextBar',24:'linked',29:'extraLap'}
trials = {1:[0,30,60,90,119,120,121,150,180,210,239,240,241,270,310,359],
          2:[0,29,30,59,60,61,90,119,120,121,145,179,212,239],
          3:[0,59,60,90,119,120,135,150,165,180,199,299],
          4:[0,60,119,120,179,180,181,210,239,240,270,300,385,419]}

def state(view,tick):
    assert view in trials and type(tick)==int and -600<=tick<600
    origin = 120 if view==4 else 0
    t = tick-origin
    # One source, 8 m/s. Only the location of the target changes.
    return dict(view=view,tick=tick,offset=t,passed=int(t>=60 and view!=1),
                layers=1+int(t>=120)+int(t>=240) if view==1 else 0)

def pilot_rows():
    return [state(v,t) for v,ts in trials.items() for t in ts]

def check_clock():
    assert (RATE, FRAME, BEAT, BAR, CROSS)==(48000,800,24000,96000,48000)
    assert [state(1,t)['layers'] for t in (119,120,239,240)]==[1,2,2,3]
    for view,at in [(2,60),(3,60),(4,180)]:
        assert not state(view,at-1)['passed'] and state(view,at)['passed']
        assert state(view,at)['offset']==60
    return dict(beat=BEAT//FRAME,bar=BAR//FRAME,finish=CROSS//FRAME,late=(BAR+CROSS)//FRAME)
