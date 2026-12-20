"""Episode 126. A cue clock and independent integer measurements for two cameras.

The cache experiment is a cold pass over the original floor. It does not
consume the moving festival clock or purport to measure hardware timing.
"""
from functools import lru_cache

import crowd126 as model

CUES = ((5,6),(7,9),(10,12),(13,16),(17,20),(21,24),(25,27),(28,30),(31,33),
        (36,38),(39,42),(43,44),(45,47),(48,51),(52,54),(55,57),(58,60),(61,63))
VIEWS = {i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
# A tick on this cue clock is a fraction of a spoken line. Only CLOCK advances
# simulated time. Keep every courier inside its initial metre of floor.
CLOCK = {5:(0,60),6:(60,120),7:(0,40),8:(40,80),9:(80,120),
         13:(0,120),14:(0,120),16:(0,120),
         28:(0,40),29:(40,43),30:(43,47),31:(0,1),32:(1,4),33:(4,4),
         58:(0,40),59:(40,80),60:(80,120),61:(0,40),62:(40,80),63:(80,120)}
# D10 reveals fields on a single card. Later steps count completed records.
# D16 rewinds to the eviction boundary, then shows all four strided passes.
STEPS = {36:(0,0),37:(0,4),38:(4,4),39:(0,0),40:(0,1),41:(1,1),42:(1,1),
         43:(0,1),44:(1,4),45:(0,0),46:(0,1),47:(1,4),
         48:(0,2048),49:(2048,4096),50:(4096,4096),51:(4096,4096),
         52:(0,0),53:(0,1024),54:(1024,1025),
         55:(0,64),56:(64,65),57:(65,4096),
         **{i:(4096,4096) for i in range(58,64)}}
EXTRA = {29:(20,40),30:(15,45),32:(20,40),37:(15,45),44:(20,40),
         47:(20,40),53:(6,12,18,24),57:(14,15,29,30,44,45)}
KEYS = ((5,0),(6,60),(7,0),(9,60),(12,30),(13,30),(14,30),(15,30),
        (20,30),(22,30),(24,30),(26,30),(27,30),(29,0),(29,40),(30,60),
        (31,0),(31,60),(32,40),(32,60),(38,30),(42,30),(44,60),(46,60),
        (47,60),(48,30),(51,30),(53,60),(54,60),(55,60),(56,60),(57,60),
        (58,30),(59,30),(60,30),(63,60))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and integer tick in 0..60')

    def at(interval):
        a,b = interval.get(i,(0,0))
        # Hold the first four requests and each return to the first tray.
        if interval is STEPS and i in (53,57):
            path = ([(0,0),(24,4),(60,1024)] if i==53 else
                    [(0,65),(14,1024),(15,1025),(29,2048),(30,2049),
                     (44,3072),(45,3073),(60,4096)])
            for (lo,p),(hi,q) in zip(path,path[1:]):
                if tick<=hi:
                    return p+((q-p)*(tick-lo)+(hi-lo)//2)//(hi-lo)
        return a+((b-a)*tick+30)//60

    v = VIEWS[i]
    clock = at(CLOCK)
    return dict(id=i,view=v,tick=tick,clock=clock,draw=v!=2 and i!=14,
                move=(v in (1,2,4,8,17,18) and i!=15),step=at(STEPS),
                phase=clock%model.PHASES if v==8 else 0)


def pilot():
    for i in VIEWS:
        ticks = {30,*EXTRA.get(i,())}
        for intervals in (CLOCK,STEPS):
            if i in intervals and intervals[i][0]!=intervals[i][1]:
                ticks.update((0,60))
        for t in sorted(ticks):
            yield pose(i,t)


@lru_cache(maxsize=1)
def _baseline():
    """Run each access order once. Compare the records themselves in ID order."""
    rows = model.fleet()
    focus = 32*model.SIDE+32
    candidates,near = model.neighbours(rows,focus,model.index_by_cell(rows))
    if near!=model.neighbours(rows,focus)[1]:
        raise ValueError('Grid missed a neighbour')
    groups = model.survey(rows)['frozenSnapshotByPhase']['queries']
    result = tuple(model.advance(r) for r in rows)
    fills = {}
    # Replay the strided trace for the workstation view. Occupancy is not a
    # count of unique reads: it stays at 64 when the first tray is evicted.
    desk = [(0,0,-1)]
    for name,options in [('scattered',dict(layout='scattered')),('packed',{}),
                         ('strided',dict(order='phase'))]:
        after,info = model.run(rows,keep=len(rows),**options)
        if after!=result:
            raise ValueError(f'Movement changed in {name}')
        trace = info['trace']
        fills[name] = (0,)+tuple(r['fills'] for r in trace)
        if name=='strided':
            cache = model.Cache(info['capacityLines'])
            for event in trace:
                line, = event['lines']
                cache.access(line,False)
                cache.access(line,True)
                if cache.fills!=event['fills']:
                    raise ValueError('Workstation trace disagrees with cold pass')
                desk.append((len(cache.resident),int(0 in cache.resident),event['id']))
    return (rows[focus],len(candidates),len(near),groups,model.delayed(),fills,desk)


def expected(row):
    """Exact state required of *each* camera's Unity trace, with no float coercion."""
    want = pose(row['id'],row['tick'])
    if row!=want or any(type(row[k])!=type(v) for k,v in want.items()):
        raise ValueError('Changed crowd cue')
    record,candidates,near,groups,delay,fills,desk = _baseline()
    n = row['step'] if row['view']>=11 else 0
    t = row['clock'] if row['move'] else 0
    x,z = model.advance(record,t)[:2]
    sample = delay[row['clock']] if row['view']==9 else {}
    resident,first,action = desk[n]
    return dict(drawn=model.COUNT if row['draw'] else 0,updates=t*model.COUNT,
                x=x,z=z,candidates=candidates,nearby=near,phaseSize=groups[row['phase']],
                distance=sample.get('distance',-1),current=sample.get('current',-1),
                remembered=sample.get('remembered',-1),
                scattered=fills['scattered'][n],packed=fills['packed'][n],
                strided=fills['strided'][n],resident=resident,first=first,same=1,action=action)
