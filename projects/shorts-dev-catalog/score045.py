"""One clock for the two paths, the animated FBX, the counters and the teaching markers."""
from cliff045 import route, timed_return
from math import sin,pi

starts=(2,7,12,20,27,32,39,46)
durations={i:24 for i in range(2,49) if i not in (19,26,45)}
durations.update({5:38,13:54,14:39,15:39,25:42,28:40,29:40,31:44,35:45,36:30,38:54,42:44,43:36,47:42,48:42})

def scene(i):
    assert i in durations
    return sum(i>=v for v in starts)

def span(i):
    return 0,durations[i]

def clamp(t):
    return min(1.,max(0.,t))

def ramp(t,a,b):
    return clamp((t-a)/(b-a))

def state():
    return dict(x=-7.,y=0.,mode=0,phase=0,direction=1,gems=0,gx=0.,gy=0.,hand=0,
                bag=0,plus=0,gate=0.,bridge=0,charge=0,life=2,wall=9.,timer=-1)

def run(s,x,phase):
    s.update(x=x,mode=1,phase=int(phase*120)%60)

def fly(s,u,x0,x1,drop=False):
    # Flight reaches the lip at u=1. From there, the two outcomes diverge.
    x=x0+(x1-x0)*clamp(u)
    y=10.4*u*(1-u) if u<1 else (-1.68*ramp(u,1,1.22)**2 if drop else 0)
    mode=2 if u<.25 else 3 if u<1 or drop else 4
    phase=round(59*clamp(4*u if mode==2 else (u-.25)/.97 if mode==3 else (u-1)/.22))
    s.update(x=x,y=y,mode=mode,phase=phase)

def cross(s,u,amount,drop,on_touch=False,missing=False):
    s.update(x=-4.4,gems=amount,gx=0.,gy=3.55,gate=int(missing))
    if u<=0:return
    fly(s,u,-4.4,2.12 if drop and not missing else 5.0,drop)
    if s['x']<-.84:return
    if on_touch:
        s.update(gems=0,bag=amount)
    elif u>=1.09 and drop:
        s.update(gems=0)
    elif u>=1 and not drop:
        s.update(gems=0,bag=route('leap',amount)[-1].secured,plus=1)
    else:
        s.update(hand=amount,gx=s['x']-2.5,gy=s['y']+1.45)

def walk(s,u):
    s.update(bridge=1,gems=1,gx=3.1,gy=1.55)
    if 0<u<1:run(s,-7+14*u,u)
    else:s['x']=-7+14*u
    if s['x']>2.2:s.update(gems=0,bag=route('bridge')[-1].secured)

def paths(s,i,t,k):
    if not k:
        u=0 if i==2 or 7<=i<=8 or i==12 or i==16 else 1
        if i in (3,9,17):u=t
        if i==13:u=t*2 if t<.5 else t*2-1
        walk(s,u)
        if 13<=i<=15 and (i!=13 or t>=.5):s['bag']+=1
        return
    amount=1 if i<=7 else 1+int(t>=.3)+int(t>=.6) if i==8 else 3
    p={5:t,6:1,14:t,15:t,18:t}.get(i,0)
    cross(s,1.24*p,amount,i in (5,6,14))
    if i in (2,3,7,8,9):s['x']=-7
    elif i in (4,10):run(s,-7+2.6*t,t*.22)

def receipt(s,i,t,k):
    if i in (20,21):
        u=.7*t if i==20 else .7+.54*t
    elif i in (22,23,24):
        u={22:0,23:.7*t,24:.7+.54*t}[i]
    else:u=1.24*t
    cross(s,u,3,i!=25,not k)

def switch(s,i,t,k):
    s['bridge']=1
    if i in (27,30) or (i==28 and k):
        run(s,-7+4.7*t,.34*t)
    elif (i==28 or i==29) and not k:
        fly(s,1.23*t,-5.2,4.25)
    elif (i==29 or i==31) and k:
        u=ramp(t,0,.61)
        fly(s,u,-5.2,-.72)
        s['y']+=.82*u
        if u>=1:
            s['gate']=ramp(t,.61,.85)
            s['y']=.82-.59*s['gate']
    else:s['x']=-2.3

def timer(s,i,t,k):
    # Seconds are measured on the visible example clock, independent of narration length.
    if i<=34:
        # Top shows the original pursuit. Bottom switches roles on contact.
        forward=i==32 or not k
        u=t if i==32 else 1
        s.update(bridge=1,gems=int(i==32 and k and u<.86),gx=1.,gy=1.55)
        if forward:
            run(s,-6+7*u,.56*u)
            s.update(wall=-8.75+7*u)
            if i>32:s.update(mode=0,phase=int(34*t))
        else:
            retreat=t if i==33 else 1
            run(s,1-7*retreat,.56*retreat)
            s.update(direction=-1,wall=-1.75-7*retreat)
            if i==34:
                run(s,-6+7*t,.56*t)
                s.update(direction=1,wall=-8.75+7*t)
        return
    delay=1. if k else 0.
    seconds={35:3*t,36:2*t,37:2 if not k else t,38:3.6*t}[i]
    s.update(timer=round(100*seconds),bridge=int(timed_return(3,seconds)))
    if i==35:return
    if k:
        s.update(gems=int(seconds<1),gx=-7,gy=1.45,hand=int(1<=seconds<3.38))
        if seconds<1:
            s.update(x=-5-2*seconds,direction=-1)
            return
        run(s,-7+2*clamp((seconds-1)/.38),clamp((seconds-1)/.38)*.2)
    else:s['x']=-5
    u=max(0,(seconds-delay-.38)/1.62)
    if u>0:fly(s,u,-5,1.85,bool(k))
    if not k and seconds>=2:
        run(s,1.85+4.8*ramp(seconds,2,2.74),.52*ramp(seconds,2,2.74))
        if seconds>=2.74:s.update(mode=0,phase=int(t*30))

def recovery(s,i,t,k):
    s['bridge']=1
    s['wall']=8
    if i<=42:
        u={39:0,40:t,41:1,42:1-clamp(t/.72)}[i]
        run(s,-7+8*u,.63*u)
        if i==42:s['direction']=-1
        if i in (41,42) or u>.94:s['charge']=1
        if i==42 and t>.8:s.update(charge=0,life=3)
    else:
        # Same moving wall. A late approach is safe after the pulse retracts.
        s['wall']=8-8*sin(pi*t)
        a=ramp(t,.5,1) if not k else min(1,t*2)
        run(s,-7+7*a,.6*a)
        if k and t>=.5:
            s.update(x=-7*clamp((t-.5)*3),life=1,direction=-1)
        if not k and t>=.98:s['charge']=1

def lane(i,t,k):
    s=state()
    s['phase']=round(50*t)
    view=scene(i)
    if view<=3:paths(s,i,t,k)
    elif view==4:receipt(s,i,t,k)
    elif view==5:switch(s,i,t,k)
    elif view==6:timer(s,i,t,k)
    elif view==7:recovery(s,i,t,k)
    else:cross(s,1.24*t,3,not k,i==46,not k)
    return s

def pose(i,tick):
    assert 0<=tick<=durations[i]
    row=dict(id=i,tick=tick,view=scene(i))
    for k in (0,1):
        for name,v in lane(i,tick/durations[i],k).items():
            row[name+str(k)]=round(v*10000) if name in ('x','y','gx','gy','wall','gate') else v
    return row

def testposes():
    for i,n in durations.items():
        steps={0,n//2,n}
        if i in (5,13,14,15,20,23,24,25,29,31,36,38,42,43,47,48):
            steps.update((round(.33*n),round(.74*n),round(.87*n)))
        if i==38:steps.update((29,30,44,45,46))
        for tick in sorted(steps):yield pose(i,tick)
