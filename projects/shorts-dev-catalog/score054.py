"""Timing and independent linear reference values for the lantern demonstrations."""
from blend054 import combine

SCENES = [(3,4,5),(6,7,8),(9,10,11,12),(16,17,18,19),(20,21,22,23),
          (26,27,28),(29,30,31,32,33),(34,35,36),(41,42,43,44),
          (45,46,47,48),(49,50,51)]
VIEWS = {i:v for v,seq in enumerate(SCENES,1) for i in seq}
TICKS = {i:48 for i in VIEWS}
TICKS.update({3:84,7:84,16:78,20:70,27:72,32:100,41:84,47:76,50:95})
ENDS = {seq[-1] for seq in SCENES}
CLOCK = set()
GAME = set(range(1,54)) - set(VIEWS)
MODES = ('add','multiply','screen','alpha')

def span(i):
    return (0,TICKS[i])

def ramp(x,a=.08,b=.91):
    u=max(0.,min(1.,(x-a)/(b-a)))
    return u*u*(3-2*u)

def target(mode,b,f,alpha=1.,rim=0.):
    return dict(mode=MODES.index(mode),back=round(b,6),front=round(f,6),
                alpha=round(alpha,6),rim=round(rim,5))

def panels(i,t):
    if i in range(9,13):
        light=0 if i==9 else .4*ramp(t) if i==10 else .4
        return [target('add',.2,light)]
    if 16<=i<=19:
        return [target('add',.2,.4),target('add',.2+.7*ramp(t) if i==16 else .9,.4)]
    if 20<=i<=23:
        return [target('add',.9,.4),target('alpha',.9,.4,.5*ramp(t) if i==20 else .5)]
    if 26<=i<=28:
        border=0 if i==26 else ramp(t) if i==27 else 1
        return [target('add',.9,.4),target('add',.9,.4,rim=border)]
    if 34<=i<=36:
        return [target('multiply',.9,1-.5*(ramp(t) if i==34 else 1))]
    if 41<=i<=44:
        f=1-.5*(ramp(t) if i==41 else 1)
        return [target('multiply',b,f) for b in (.9,.2)]
    if 45<=i<=48:
        f=0 if i<47 else .4*ramp(t) if i==47 else .4
        return [target('add',.9,.4),target('screen',.9,f)]
    if 49<=i<=51:
        opacity=.5*(1-ramp(t)) if i==49 else ramp(t,.15,.8) if i==50 else 1-.5*ramp(t)
        return [target('alpha',.9,.4,opacity)]
    return []

def pose(i,tick):
    if i not in TICKS or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    t=tick/TICKS[i]
    phase=round(t,6)
    on=[0.,0.,0.]
    if 3<=i<=5:
        on=[1. if i>j else ramp(t) if i==j else 0. for j in (3,4,5)]
    if 29<=i<=33:
        on=[0. if i<30 else ramp(t) if i==30 else 1.,
            ramp(t,.08,.47) if i==32 else float(i>32),
            ramp(t,.53,.94) if i==32 else float(i>32)]
    return dict(id=i,tick=tick,view=VIEWS[i],u=phase,
                amount=[round(k,6) for k in on],panels=panels(i,t))

def expected(s):
    """Probe colors, ordered left to right. Probe the shared center for three layers."""
    if s['view'] in (1,7):
        return [s['amount'] if s['view']==1 else [1-k for k in s['amount']]]
    if s['view']==2:
        return [[.2,.4,.6]]
    points=[]
    for panel in s['panels']:
        mode=MODES[panel['mode']]
        b,f,a=panel['back'],panel['front'],panel['alpha']
        bg=(b,.30,.4) if s['view']==3 else (b,)*3
        fg=(f,.75*f,.5*f) if s['view']==3 else (f,)*3
        points.append([combine(mode,x,y,a) for x,y in zip(bg,fg,strict=True)])
    return points

def testposes():
    for i,d in TICKS.items():
        steps={0,d//4,d//2,d*3//4,d}
        if i in (3,4,5,7,10,16,20,27,30,32,34,41,47,50,51):
            steps.update(range(0,d,10))
        for tick in sorted(steps):
            yield pose(i,tick)
