"""Shot clock for the fictional atmosphere. No conversion to narration time here."""
from functools import lru_cache
from math import floor
from section103 import section

CUES = ((3,8),(9,14),(15,20),(21,31),(32,38),(39,43),(44,50),(51,53))
VIEWS = {i:k for k,(first,last) in enumerate(CUES,1) for i in range(first,last+1)}


def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)


def pose(i,tick):
    if type(i) is not int or i not in VIEWS or type(tick) is not int or not 0<=tick<=60:
        raise ValueError('Expected a demo line and a 0..60 time sample')
    view=VIEWS[i]
    a,b=CUES[view-1]
    t=tick/60
    phase=(i-a+t)/(b-a+1)
    height=75.
    if view==6:
        height=2+22*smooth((i-41+t)/2)
    if view==7:
        # Continue the live camera, replacing the lower comparison with the cross section.
        height=24+51*smooth((i-44+t)/6)
    count=32
    if view==4:
        count=max(0,min(32,floor(8*(i-27+t)+1e-8)))
    return dict(id=i,view=view,stage=i-a,tick=tick,phase=phase,height=height,count=count)


@lru_cache(maxsize=96)
def data(height,count):
    return section(height,count)


def scene(row):
    if pose(row['id'],row['tick'])!=row:
        raise ValueError('Unexpected timing or viewing height')
    sky=data(row['height'],row['count'])
    if row['view']==4 and 2<=row['stage']<=5:
        assert sky['shown']==0
        full=data(row['height'],32)
        sky=dict(sky, sunArrows=full['sunArrows'][60:64], eyeArrows=full['eyeArrows'][60:64])
    return dict(row,sky=sky)


def pilot():
    for i in VIEWS:
        ticks={0,30,60}
        if i in (41,42,44,45,46,47,48,49):
            ticks.update((15,45))
        if 27<=i<=30:
            ticks.update((8,15,23,38,45,53))
        for tick in sorted(ticks):
            yield pose(i,tick)
