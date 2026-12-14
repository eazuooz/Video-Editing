"""Shared scene times and foot poses for the nine jump experiments."""
from fractions import Fraction as Q
from functools import lru_cache
import airtime056 as air

SCENES = [tuple(range(a,b+1)) for a,b in ((3,7),(10,15),(18,23),(25,29),
                                            (30,36),(39,44),(45,50),(51,55),(56,58))]
VIEWS = {i:v for v,seq in enumerate(SCENES,1) for i in seq}
GAME = set(range(1,61))-set(VIEWS)
ENDS = {seq[-1] for seq in SCENES}
TICKS = {i:48 for i in VIEWS}
TICKS.update({i:72 for i in (4,5,7,14,15,22,23,25,29,30,36,53,55,57,58)})
CLOCK = set()
N = 'uniform'
D = 'quick_drop'
S = 'sustain'
L = 'peak_assist'

def span(i):
    return 0,TICKS[i]


def rounded(x):
    return round(float(x),7)


def point(x,y,kind):
    return dict(x=rounded(x),y=rounded(y),kind=kind)


def motion(path,t,view,k):
    # A common ground reference for both actors. In D5 use elapsed time since each apex.
    end=air.duration(path)
    apex=air.peak(path)
    t=min(end,t)
    state=air.state_at(path,t)
    if view==5:
        dx=air.correction(path,t)
        x=Q(3,5)+k*2+dx
    elif view in (2,3):
        dx=Q(0)
        x=1+2*k
    else:
        dx=t*Q(3)/end
        x=Q(1,2)+dx
    points=[]
    # Each mark along the path represents the same amount of time.
    if view in (1,4):
        for j in range(int(t*20)+1):
            when=Q(j,20)
            p=air.state_at(path,when)
            points.append(point(Q(1,2)+3*when/end,p.height,2 if view==4 and abs(p.speed)<2 else 1))
    elif view==5:
        for j in range(int(dx*20)+1):
            p=air.state_at(path,apex.t+Q(j,20))
            points.append(point(Q(3,5)+2*k+Q(j,20),p.height,k))
    return dict(x=rounded(x),y=rounded(state.height),v=rounded(state.speed),t=rounded(t),
                top=rounded(apex.height),path=path,dx=rounded(dx),dots=points,
                atEnd=t==end,light=path==L and abs(state.speed)<2,
                landedInside=view==5 and t==end and air.on_target(dx))


def times(i,u):
    v=VIEWS[i]
    if v==1:
        return [N],[{3:0,4:u,5:u,6:(1+u)/2,7:u}[i]]
    if v==2:
        t={10:0,11:Q(1,2),12:u/2,13:(2+u)/4,14:(1+u)/2,15:u}[i]
        return [N,D],[t,t]
    if v==3:
        t={18:0,19:11*u/100,20:11*u/100,21:11*u/100,
           22:Q(11,100)+u/2,23:121*u/100}[i]
        return [N,S],[t,t]
    if v==4:
        return [L],[{25:3*u/2,26:u/4,27:Q(1,4)+u/2,
                      28:Q(1,4)+u,29:3*u/2}[i]]
    if v==5:
        # D5 opens by showing the approach, then aligns both apex clocks.
        if i==30:
            return [N,L],[u/2,3*u/4]
        dt={31:u/4,32:Q(1,4),33:u/2,34:Q(1,2),35:Q(1,2)+u/4,36:3*u/4}[i]
        return [N,L],[Q(1,2)+dt,Q(3,4)+dt]
    raise ValueError(i)


def update(last, dt):
    """Single constant-gravity step. Collision response is outside this model."""
    if dt <= 0:
        raise ValueError("Time must advance")
    speed = last.speed - 8 * dt
    return air.State(last.t + dt, last.height + speed * dt, speed)


@lru_cache(None)
def steps(hz):
    points=air.integration(hz)
    if hz==4:
        points.append(update(points[-1],Q(1,4)))
    return tuple(points)


def discrete(i,u):
    v=VIEWS[i]
    hz=8 if i in (53,54) else 60 if i==55 else 4
    # Speed is shown separately before changing the position in D7.
    if v==6:
        velocity={39:4,40:4,41:4,42:4,43:4-2*u,44:2}[i]
        z=0
    elif v==7:
        z={45:0,46:0,47:u,48:1,49:1+u,50:2+u}[i]
        velocity=2 if i<=47 else 2-2*u if i==48 else 0 if i==49 else -2
    elif v==8:
        z={51:2,52:2,53:4*u,54:4,55:30*u}[i]
        velocity=steps(hz)[int(z)].speed
    else:
        z={56:u,57:1+u,58:2*u}[i]
        velocity=2 if z<=1 else 0
    # A tween for the demonstrator only. Commit dots exclusively at integrator samples.
    a=steps(hz)[int(z)]
    b=steps(hz)[min(int(z)+1,len(steps(hz))-1)]
    f=z-int(z)
    t=a.t+f*(b.t-a.t)
    height=a.height+f*(b.height-a.height)
    def x(when):
        return Q(1,2)+(4 if v!=8 else 6)*when
    dots=[point(x(p.t),p.height,3) for p in steps(hz)[:int(z)+1]]
    return dict(x=rounded(x(t)),y=rounded(height),v=rounded(velocity),t=rounded(t),
                dx=rounded(x(t)-x(0)),top=1,path='discrete',dots=dots,
                atEnd=z==3 and v==7,light=False,landedInside=False,
                hz=hz,step=int(z),tween=f!=0,exactY=rounded(air.state_at(N,t).height))


def animate(i,u,a):
    path,t=a['path'],a['t']
    # 0 idle, 1 run, 2 takeoff, 3 airborne, 4 landing.
    if a['atEnd']:
        phase=1 if i not in (13,14,15,23,35) else min(1,max(0,4*float(u)-3))
        return 4,round(phase*59)
    if t==0:
        return (2,round(float(u)*20)) if i in (3,10,18,39) else (0,round(float(u)*59))
    if path=='discrete':
        return 3,round(59*min(1,t/.75))
    if t<.09:
        return 2,round(20+39*t/.09)
    return 3,round(59*(t-.09)/(float(air.duration(path))-.09))


def pose(i,tick):
    if i not in VIEWS or not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    u=Q(tick,TICKS[i])
    v=VIEWS[i]
    if v<6:
        paths,clocks=times(i,u)
        actors=[motion(path,t,v,k) for k,(path,t) in enumerate(zip(paths,clocks,strict=True))]
    else:
        actors=[discrete(i,u)]
    for a in actors:
        a['mode'],a['phase']=animate(i,u,a)
    return dict(view=v,id=i,tick=tick,u=rounded(u),actors=actors)


def testposes():
    for i,d in TICKS.items():
        samples={0,d//4,d//2,3*d//4,d}
        if i in (4,7,13,14,21,22,23,25,28,29,30,33,35,36,43,47,49,50,53,55,58):
            samples.update(range(0,d,6))
        for tick in sorted(samples):
            yield pose(i,tick)
