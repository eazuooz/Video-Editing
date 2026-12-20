"""138. A spoken line has a 0..60 review phase. The map itself runs at 60 Hz."""
from functools import lru_cache
import atlas138 as m

WORLD=m.build()
# Read back exactly the seed bytes and regenerate independently for the last view.
REPLAY=m.restore(bytes.fromhex(WORLD['seed']),m.VERSION)
if REPLAY!=WORLD:
    raise RuntimeError('Seed replay differs')
MODEL=m.report()
VIEWS={i:i//3 for i in range(3,54)}
CUES=tuple((v*3,v*3+1,v*3+2) for v in range(1,18))
# Inclusive spans. Revisit the bend under two lenses. Separate the actual
# route and its overlay from the earlier abstract tree of endpoint pairs.
SPANS=(
    ((1380,1399),(1400,1419),(1420,1439)),
    ((0,89),(90,149),(150,209)),
    ((210,240),(240,270),(270,299)),
    ((299,300),(300,308),(308,315)),
    ((315,344),(344,345),(345,375)),
    ((315,331),(331,375),(375,389)),
    ((390,405),(405,419),(420,449)),
    ((450,479),(480,509),(510,629)),
    ((630,674),(675,699),(700,734)),
    ((735,779),(780,824),(825,869)),
    ((869,869),(870,917),(918,965)),
    ((966,995),(996,1084),(1085,1085)),
    ((1086,1095),(1095,1101),(1102,1107)),
    ((1107,1126),(1126,1135),(1135,1145)),
    ((1146,1185),(1185,1234),(1234,1253)),
    ((1254,1340),(1340,1360),(1360,1379)),
    ((1380,1399),(1400,1419),(1420,1439)),
)
KEYS=tuple((i,60) for i in VIEWS)
FOCUS=WORLD['segments'][WORLD['focus']]
ORIGIN=FOCUS['ends'][0]
PIVOTS={6:(15,45,75),26:(510,540,570,600),37:(996,1011,1026,1041,1056,1071),
        48:(1254,1266,1278,1290,1302,1314,1326,1338)}


def camera(view):
    # cx, cz, width in metres, elevation in degrees
    if view in (4,5):
        return (7.5,7.,13.5,79.)
    if view in (13,14,15):
        return (9.5,8.2,11.,53.)
    return (10.,7.,23.5,66.)


def clock(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demo cue and integer review phase 0..60')
    a,b=SPANS[VIEWS[i]-1][i%3]
    t=min(54,max(0,tick-3))
    # Longer passages skip some source ticks. Preserve each new mark's
    # very first sample in the score, without changing the simulation clock.
    for event in PIVOTS.get(i,()):
        if round((event-a)*54/(b-a))==t:
            return event
    return a+((b-a)*t+27)//54


@lru_cache(maxsize=1600)
def snapshot(view,k):
    return m.frame(k,REPLAY if view==17 else WORLD)


def flatten(pairs):
    return [x for pair in pairs for x in pair]


def pairs(path):
    return list(zip(path,path[1:]))


def reached(frame,limit=None):
    """BFS on the painted cells and crossings only, starting at the camp."""
    camp=WORLD['places'][0]['cell']
    edges={tuple(sorted(pair)) for pair in frame['gates']}
    for path in frame['roads']:
        edges.update(tuple(sorted(pair)) for pair in pairs(path))
    cells={camp}
    steps=0
    while limit is None or steps<limit:
        extra={b if a in cells else a for a,b in edges if a in cells or b in cells}
        if not extra-cells:
            break
        cells.update(extra)
        steps+=1
    return sum(1<<j for j,c in enumerate(WORLD['sites']) if c in cells)


def pose(i,tick):
    k=clock(i,tick)
    v=VIEWS[i]
    r=snapshot(v,k)
    w=REPLAY if v==17 else WORLD
    event=r['event']
    blocked=event['zone'] if event and event['action']=='blocked' else -1
    places=[p['site'] for p in r['places']]
    preview=r['preview']
    active=preview['path'] if preview else []
    focus=w['segments'][w['focus']]
    ghost=focus['short']['path'] if v==15 else focus['cheap']['path'] if i==4 else []
    # No terrain labels or winners are sent. Unity reconstructs the metric
    # and all cells from the seed. The arrays below are the actual CPU plan.
    return dict(id=i,view=v,tick=tick,clock=k,seed=int(w['seed'],16),bend=r['bend'],
                zones=[-1 if b is None else m.BIOMES.index(b) for b in r['zones']],
                blocked=blocked,places=places+[-1]*(4-len(places)),
                candidates=sum(1<<j for j in r['bossCandidates']),
                gates=flatten(r['gates']),trees=flatten(r['trees']),active=active,ghost=ghost,
                roads=flatten(pair for path in r['roads'] for pair in pairs(path)),
                spread=(k-1340) if i in (49,50) else -1)


def poses():
    extra={
        7:(90,104,105,120,134,135),8:(165,194,195),9:(211,228),10:(258,269),
        15:(330,343),16:(344,345),17:(346,360),19:(344,345,346),
        34:(870,894),35:(918,942),36:(966,981),
        42:(1108,1114,1120,1126),45:(1162,1168,1174,1180),
        46:(1186,1192,1198,1204,1210,1216,1222,1228,1234),
        **PIVOTS,
    }
    out=[]
    for i in VIEWS:
        ticks={0,30,60}
        for k in extra.get(i,()):
            ticks.add(min(range(61),key=lambda t:abs(clock(i,t)-k)))
        out.extend(pose(i,t) for t in sorted(ticks))
    return out
