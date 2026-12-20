"""Integer cue clock for the harbour pilot. One score drives both screen and lights."""
from functools import lru_cache
from math import dist

import depot127 as depot

CUES = ((3,4),(5,6),(7,9),(10,11),(12,14),(15,17),(18,20),(21,23),(24,26),
        (27,29),(30,32),(33,35),(36,38),(39,41),(42,44),(48,50),(51,53),
        (54,56),(57,59),(60,62),(63,65),(66,67))
VIEWS = {i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
CLOCK = {3:(0,5),4:(6,11),48:(0,1),49:(2,3),50:(4,5),
         51:(0,0),52:(1,5),53:(5,5),54:(0,0),55:(0,5),56:(5,5),
         57:(0,1),58:(2,3),59:(4,5),60:(0,0),61:(0,0),62:(0,1),
         63:(1,6),64:(0,1),65:(1,6),66:(0,5),67:(6,11)}
KEYS = ((3,0),(4,60),(6,60),(7,30),(9,60),(11,60),
        (12,30),(14,60),(16,60),(17,60),(19,30),(20,30),(23,60),
        (26,60),(28,30),(29,60),(31,0),(32,45),(33,60),(35,60),
        (37,60),(38,60),(39,30),(41,60),(42,0),(44,60),
        (48,0),(50,60),(51,30),(52,60),(54,30),(55,48),(56,60),
        (57,30),(59,60),(61,30),(62,60),(63,60),(64,0),(64,60),
        (65,12),(65,60),(66,0),(67,60))


def pose(i,tick):
    """tick is a fraction of one voice cue. clock is a frame in the example."""
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a harbour cue and integer tick in 0..60')
    lo,hi = CLOCK.get(i,(0,0))
    return dict(id=i,view=VIEWS[i],tick=tick,clock=lo+((hi-lo)*tick+30)//60)


def poses():
    rows = []
    for i in VIEWS:
        ticks = {0,30,60}
        lo,hi = CLOCK.get(i,(0,0))
        if hi-lo==5:
            ticks.update((12,24,36,48))
        if hi-lo==4 or i==32:
            ticks.update((15,45))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


@lru_cache(maxsize=1)
def _model():
    """Freeze the comparison floor before any sailing examples."""
    data = depot.report()
    points = depot.formation()
    origin = points[data['center']]
    data['farthest'] = max(dist(origin,p) for p in points)
    data['peak'] = {key:max(r['decisions'] for r in data[key])
                    for key in ('simultaneous','staggered')}
    return data


def readings(row):
    """Numbers for the current frame. Decision counts are separate from checks."""
    if (not isinstance(row,dict) or not {'id','tick'}<=row.keys()
            or any(type(n)!=int for n in row.values()) or row!=pose(row['id'],row['tick'])):
        raise ValueError('Unexpected harbour pose')
    d = _model()
    k = row['clock']%d['period']
    return dict(group=k+1,simultaneous=d['simultaneous'][k]['decisions'],
                staggered=d['staggered'][k]['decisions'],
                **{field:d[field] for field in ('count','radius','spacing','center','candidates',
                    'allTests','localTests','accepted','oneCell','fps','period','farthest')},
                neighbours=len(d['hits']),grid=tuple(d['grid']),
                peak=(d['peak']['simultaneous'],d['peak']['staggered']),
                event=d['emergency']['event'],nextQuery=d['emergency']['nextQuery'],
                delay=d['emergency']['lateByFrames'])
