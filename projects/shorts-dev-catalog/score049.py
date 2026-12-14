"""Scene states for the observer, the wall strips and the three ceiling probes."""
from sight049 import MARKERS, POST, ceiling, columns, fill, observe, wall_hit

GAME = {1, 23, 37, 45}
FRONT = ((-5,5,4),)
SPLIT = ((-5,-.001,2), *FRONT)
BLUE, RED = MARKERS[1], MARKERS[0]


def view(i):
    if i in GAME or not 2 <= i <= 48:
        raise ValueError(i)
    return next(j for j, last in enumerate((4,9,16,22,30,36,44,48),1) if i<=last)


def span(i):
    view(i)
    if i in (4,6,9,13,16,21,24,26,29,34,36,38,40,44,47):
        return 0,0
    if i in (18,20):
        return 0,60
    if i in (19,22):
        return 0,36
    if i in (11,14,27,30,35,39,42,48):
        return 0,48
    if i==46:
        return 0,96
    return 0,30


def _ease(u):
    x=max(0,min(1,(u-.06)/.88))
    return x*x*(3-2*x)


def _timer(i,tick):
    # One scene tick is one output frame. Do not stretch the clock to fill speech.
    if i==17:
        return 0, False
    if i==19:
        return (min(tick,30) if tick<=30 else 0), tick>30
    if i==22:
        return 0, True
    if i in (18,20):
        v=0
        for _ in range(tick):
            v=fill(v,True)
        return v,False
    return 60,False


def _room(s):
    i,t=s['id'],s['progress']
    x=2.25*(t if i==46 else int(i>46))
    eye=x,0
    count,blocked=_timer(i,s['tick'])
    # Block the blue ray one metre from its goal without moving the post.
    walls=(POST,(-3.1,-1.9,5)) if blocked else (POST,)
    close,front,_,visible=observe(eye,walls=walls)
    direct=[p for p in MARKERS if wall_hit(eye,p,walls)==p and p in front]
    assert direct==visible
    s.update(eye=x, clock=count, blocked=blocked, closeCount=len(close),
             frontCount=len(front), visibleCount=len(visible),
             pov=i==2 or i==48, goals=[])
    for k,p in enumerate(MARKERS if s['view']==3 else MARKERS[:2]):
        hit=wall_hit(eye,p,walls) if i in (10,15) or p in front else p
        f=0
        if i==5:
            f=t if k==0 else 0
        elif i==6:
            f=int(k==0)
        elif i==7:
            f=t if k==1 else 1
        elif i in (8,9,10,15,46,47) or (i in (14,16) and p in front):
            f=t if i in (10,14) else 1
        elif 17<=i<=22:
            f=int(k==1)
        faded=(i==12 and p not in close) or (i in (13,14,16) and p not in front)
        s['goals'].append(dict(x=p[0],z=p[1],hx=hit[0],hz=hit[1],length=f,
            clear=p==hit,faded=faded,eligible=p in front,active=p in visible))
    s['rays']=sum(g['length']>0 for g in s['goals'])
    if i in (18,19,20):
        assert (not blocked)==(BLUE in visible)


def _strips(s):
    i,t=s['id'],s['progress']
    rows=list(columns(33,SPLIT if i<31 else FRONT))
    s.update(bars=[],blend=(t if i==35 else int(i<31 or i>35)))
    for k,((x,z),forward,path) in enumerate(rows):
        # The numerator is the same wall height throughout.
        height=path+(forward-path)*s['blend']
        if i==24:
            ray=False
        elif i in (26,27,28,29):
            ray=k in (8,24)
        elif i==25:
            ray=k%4==0 and k<=round(t*32)
        else:
            ray=k%4==0 or i==30 and k<=round(t*32)
        if i<=26:
            show=False
        elif i<=29:
            show=k in (8,24) and (i!=27 or k==8 or t>.48)
        elif i==30:
            show=k in (8,24) or k<=round(t*32)
        else:
            show=True
        s['bars'].append(dict(x=x,z=z,height=height,ray=ray,show=show))
    s.update(rays=sum(r['ray']for r in s['bars']),
             edge=s['bars'][0]['height'],middle=s['bars'][16]['height'])
    assert all(r['z']==(2 if i<31 and k<16 else 4) for k,r in enumerate(s['bars']))


def _roof(s):
    i=s['id']
    peak=i>=42
    probes=[(0,2.8),(1,3),(1,2.8)] if peak else [(0,2.88),(0,3),(0,3.12)]
    a=ceiling(probes)
    s.update(peak=peak,valid=a is not None,angle=a or 0,
             heights=[y for side,y in probes],rays=1 if i==38 else 3)
    if peak:
        assert a is None and s['heights'][2]==s['heights'][0]


def pose(i,tick):
    last=span(i)[1]
    if not 0<=tick<=last:
        raise ValueError((i,tick))
    u=tick/last if last else 1.
    s=dict(id=i,view=view(i),tick=tick,progress=round(_ease(u),6))
    if s['view'] in (1,2,3,4,8):
        _room(s)
    elif s['view'] in (5,6):
        _strips(s)
    else:
        _roof(s)
    return s


def testposes():
    for i in range(2,49):
        if i in GAME:
            continue
        n=span(i)[1]
        ticks={0,n//2,n}
        if n>=48:
            ticks.update((n//4,n*3//4))
        if i in (18,20):
            ticks.add(59)
        if i==19:
            ticks.update((30,31))
        if i==46:
            ticks.update(range(0,97,4))
        for k in sorted(ticks):
            yield pose(i,k)
