"""Episode 132. Review-cue ticks and the independent 60 Hz drill clock."""
from functools import lru_cache
from math import cos, radians, sin
import turns132 as model


CUES = ((3,5),(6,9),(10,13),(14,17),(18,21),(24,26),(27,29),(30,31),
        (32,35),(36,39),(40,42),(43,46),(47,49),(50,53),(54,57),(58,59),
        (60,62),(63,66))
VIEWS = {i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
CASES = ('free','one','light3','heavy3','limit5','limit7','limit9','interrupted')
MODES = (0,0,1,1,1,2,3,2,5,5,5,4,6,4,4,4,7,7)
# -1 is a setup view before requests are admitted. Never charge a turn then.
TIMES = {
    3:(-1,-1),4:(-1,-1),5:(-1,0),6:(0,29),7:(29,30),8:(30,30),9:(30,60),
    10:(-1,-1),11:(0,12),12:(12,30),13:(30,59),14:(59,60),15:(60,60),
    16:(60,78),17:(78,90),18:(90,240),19:(240,419),20:(419,420),21:(420,480),
    24:(-1,0),25:(0,29),26:(29,30),27:(-1,0),28:(0,29),29:(29,30),
    30:(30,30),31:(30,30),32:(-1,-1),33:(-1,-1),34:(-1,-1),35:(-1,-1),
    36:(0,0),37:(0,12),38:(12,30),39:(30,59),40:(59,60),41:(60,90),42:(90,120),
    43:(-1,0),44:(0,30),45:(30,90),46:(90,119),47:(-1,20),48:(20,30),49:(30,120),
    50:(0,30),51:(30,120),52:(120,120),53:(120,120),54:(120,180),55:(180,240),
    56:(240,360),57:(360,360),58:(360,360),59:(360,360),60:(0,12),
    61:(12,24),62:(24,24),63:(24,24),64:(24,41),65:(41,54),66:(54,84)
}
KEYS = ((3,30),(4,30),(5,60),(6,60),(7,60),(8,30),(10,30),(12,60),
        (13,60),(14,60),(17,60),(19,60),(20,60),(21,60),(26,60),(29,60),
        (31,30),(33,30),(34,30),(36,30),(38,60),(39,60),(40,60),(41,60),
        (42,60),(44,60),(46,60),(47,60),(48,60),(49,60),(52,30),(54,60),
        (55,60),(57,30),(59,30),(61,55),(61,60),(64,60),(65,60),(66,60))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a robot cue and review tick 0..60')
    view = VIEWS[i]
    a,b = TIMES[i]
    clock = a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=clock,mode=MODES[view-1])


def poses():
    rows = []
    for i,(a,b) in TIMES.items():
        ticks = {30} if a==b else {0,15,30,45,60} if b-a>1 else {0,60}
        ticks.update(t for j,t in KEYS if j==i)
        if b-a>1:
            # Include every reachable grant and contact even on a long wait.
            for t in range(61):
                k = pose(i,t)['clock']
                if k%30==0 and (t==0 or pose(i,t-1)['clock']!=k):
                    ticks.add(t)
        if i in (45,49,51):
            ticks.add(20)
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


def chart(view):
    return 1 if view==8 else 2 if view in (14,15) else 3 if view==16 else 0


@lru_cache(None)
def schedule(mode):
    return model.trial(CASES[mode])


def snapshot(mode,clock):
    turns = schedule(mode)
    if clock==-1:
        # Pose at the ring before the clock starts. The order is a preview.
        return dict(tick=-1,robots=[dict(model._robot(r,0),phase='waiting',holds=False)
                                    for r in sorted(turns,key=lambda s:s['id'])],
                    queue=[r['id'] for r in turns],holders=[],hits=[],spent=0,
                    releases=[],grants=[],points=0,total=0)
    return model.frame(turns,min(clock,model.duration(turns)))


def project(x,y,z):
    angle = radians(56)
    return [426+75*x,500-75*(z*sin(angle)+y*cos(angle))]


def summary_rows(row):
    board = chart(row['view'])
    if not board:
        return []
    out = []
    for mode in ((2,3) if board==1 else (4,5,6)):
        now = row['clock']
        turns = schedule(mode)
        done = now>=model.duration(turns)
        hits = [t for t in turns if t['hit'] is not None and t['hit']<=now]
        out.append(dict(mode=mode,points=sum(t['score'] for t in hits),count=len(hits),
                        done=int(done),end=model.duration(turns)))
    return out


def meter(row):
    """Per-cell owner ID. Type markers -2 and -3 are previews, never live slots."""
    mode = row['mode']
    case = model.CASES[CASES[mode]]
    state = snapshot(mode,row['clock'])
    size = case.get('slots',case.get('budget',8))
    owners = []
    for i in state['holders']:
        cost = model.COST[model.kind(i)] if 'budget' in case else 1
        owners.extend([i]*cost)
    if row['id'] in (33,34):
        owners = [-2]*2 if row['id']==33 else [-3]*5
    return owners+[-1]*(size-len(owners))
