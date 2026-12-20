"""A clock tower seen through two apertures. Cue progress and effect time differ."""
from math import hypot
import shard176 as model

MODEL=model.report()
BASE=(345,735)
LEFT=300
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
CLOCK=((0,0,8,24),(0,0,0,0),(0,0,24,24),(48,48,48,48),
       (48,48,60,60),(60,60,72,72),(72,72,72,72),(72,72,84,84),
       (84,92,108,108),(108,108,108,108),(156,156,180,180),
       (0,0,18,24),(0,0,12,24),(0,0,24,24),(0,0,0,24),
       (24,24,24,24),(0,0,0,24),(156,156,180,180))
TRIALS=('clean shards','clean side','clean mono',*(['clean steps']*6),
        'side steps','clean steps','clean mono','clean lens','clean lens',
        'clean focus','clean focus','clean all','clean sequence')
# Actual pixel centres on the post pass. Two ticks, displaced copies, copper
# plaque, clock, right column, door, blur mid-point and seven cut regions.
PIXELS=((360,106),(360,182),(384,88),(336,200),(414,144),(359,144),
        (432,144),(360,288),(360,234),(50,50),(390,150),(410,10),
        (630,10),(30,350),(370,350),(670,230))
# Additional continuous coordinates for the exact numbers on the guide.
POINTS=tuple((x+.5,y+.5) for x,y in PIXELS)+((432.,144.),(360.,144.),
                                            (360.,234.),(360.,288.))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an experiment cue and integer progress 0..60')
    view=VIEWS[i]
    a,b=CLOCK[view-1][i%3:i%3+2]
    k=a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=k,trials=TRIALS[view-1].split())


def _case(row,j):
    return {'side':'clean','steps':'sequence'}.get(row['trials'][j],row['trials'][j])


def probe(row,j,x,y):
    p=model.probe(_case(row,j),row['clock'],x,y)
    if row['trials'][j]=='steps':
        # Teach the cuts before introducing the lens or the soft border.
        dx,dy=x-model.CENTER[0],y-model.CENTER[1]
        gain=model.POWER*model.controls('sequence',row['clock'])['lens']
        factor=gain*max(0.,1-(hypot(dx,dy)/model.RADIUS)**2)**2
        u,v=p['raw']
        p['raw']=[u+dx*factor,v+dy*factor]
        p['read']=[max(.5,min(n-.5,a)) for n,a in zip((model.W,model.H),p['raw'])]
        p['clamped']=p['read']!=p['raw']
        p['blur']=0.
    return p


def state(row,j):
    name=row['trials'][j]
    view='side' if name=='side' else 'front'
    f=model.frame(_case(row,j),row['clock'],view)
    if name=='steps':
        f['fx'].update(lens=0.,focus=0.)
    sampled=[probe(row,j,*p) for p in POINTS]
    return dict(name=name,viewName=view,fx=list(f['fx'].values()),
                projected=sum(f['projected'].values(),[]),
                parts=[p['part'] for p in sampled],
                samples=[v for p in sampled for v in (*p['raw'],p['ink'],p['blur'])])


def poses():
    rows=[]
    for i in VIEWS:
        last=None
        for t in range(61):
            r=pose(i,t)
            if r['clock']!=last or t in (0,30,60):
                rows.append(r)
            last=r['clock']
    return rows
