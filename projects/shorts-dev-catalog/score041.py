"""Two-lane blocking for 041. Unit = one teaching tile, clock = experiment steps.
All shots use the same projection and the same animated FBX at the body centre.
"""
from corner041 import compare,wall_jump,lift_extra

cases=compare()
durations={2:23,3:9,4:8,5:18,6:8,7:20,8:10,9:10,10:24,
           11:10,12:12,13:10,14:15,16:20,17:8,18:12,19:22,20:16,21:20,22:12,23:26,
           25:12,26:13,27:10,28:12,29:26,31:34,32:30,33:18,34:12,35:18,36:33,37:22,38:24,39:30}

def scene(i):
    assert i in durations
    return 1+sum(i>=z for z in (11,16,25,31,37))

def span(i):
    return 0,durations[i]

def ramp(x):
    return min(1,max(0,x))

def ease(x):
    a=ramp(x)
    return a*a*(3-2*a)

def corner(i,t,k):
    # Overlap is exactly one unit at contact. Only the clear path can move.
    x,y=1.5,0
    action,phase=3,18
    if i in (2,7):
        if i==7 and not k:return x,-1.65,0,int(22*t)
        y=-1.65*(1-t)**2
        action,phase=(2,int(t*118)) if t<.5 else (3,int(36*(t-.5)))
    elif i in (5,6):
        u=1 if i==6 else t
        if not k:
            y=-1.65*u*u
            action,phase=(4,0) if u==1 else (3,18+int(32*u))
    elif i in (8,9,10) and not k:
        y=-1.65
        action,phase=0,int(t*30)
    elif i in (10,37,39):
        path=cases['corner' if k else 'direct']
        if len(path)>1:
            x+=path[1][0]*ease(t*2)
            y=path[2][1]*ease(t*2-1)
            phase=18+int(t*24)
        else:
            y=-1.65*t*t
            phase+=int(30*t)
    elif i in (11,12,13,14):
        assert len(cases['sideBlocked' if k else 'deep'])==1
    return x,y,action,phase

def dash(i,t,k):
    # Rewind before the negative control. If the roof is closed the whole body stays still.
    x,y=1.5,0
    action,phase=1,14
    if i==16:
        x-=3.8*(1-t);phase=int(74*t)%60
    if i in (18,19) and k:
        y=ease(t) if i==18 else 1
        x+=3.4*ease(t) if i==19 else 0
        action,phase=(3,int(26*t)) if i==18 else (1,int(68*t)%60)
    if i in (20,21,22,23):
        path=cases['dash' if k else 'headBlocked']
        if len(path)>1:
            u={20:0,21:.5*t,22:.5,23:.5+.5*t}[i]
            y=path[1][1]*ease(2*u)
            x+=path[2][0]*3.4*ease(2*u-1)
            action,phase=(3,int(48*u)) if u<=.5 else (1,int(140*(u-.5))%60)
    return x,y,action,phase

def wall(i,t,k):
    gap=2-k
    x=gap+1.5
    if i!=29:return x,0,3,15
    if not wall_jump(gap):return x,-1.65*t*t,3,15+int(t*37)
    return x+3.4*t,1.85*(2*t-t*t),3,15+int(t*35)

def lift(i,t,k):
    # Continuous ride before release, followed by a ballistic rise to the measured peak.
    step=-1
    if i in (31,32):
        u=ramp((t-.41)/.59)
        deck=-1.55+1.55*ramp(t/.41)
        height=1.85 if k else .86
    elif i in (33,34,35):
        u=height=0
        deck=-1.55*(1-t) if i==33 else 0
        step=0 if i==33 and t==1 else (int(t*2) if i==34 else (int(2+t) if i==35 else -1))
    else:
        at=3-k
        timer=t*6
        step=min(int(timer),at)
        u=ramp((timer-at)/3)
        deck=0
        height=1.85 if lift_extra(at) else .86
    y=deck+height*(2*u-u*u)
    return (1.5,y,3 if u else 0,int(u*45) if u else int(38*t)),deck,step

def pose(i,tick):
    assert 0<=tick<=durations[i]
    view=scene(i)
    demo=5 if i==38 else 1 if view==6 else view
    t=tick/durations[i]
    row=dict(view=view,demo=demo,id=i,tick=tick,deck=0,extend=0,barrier=0)
    if demo==2:
        row['extend']=round(10000*(ease(t) if i==12 else int(i>12)))
        row['barrier']=round(10000*ease(2*t)) if i==14 else 0
    if demo==3:row['barrier']=round(10000*(ease(2*t) if i==20 else int(i>20)))
    for k in (0,1):
        if demo==5:
            body,deck,count=lift(i,t,k)
            row['deck']=round(deck*10000)
        else:
            body=(corner,corner,dash,wall)[demo-1](i,t,k)
            count=-1
        x,y,action,phase=body
        row.update({f'x{k}':round(x*10000),f'y{k}':round(y*10000),
                    f'mode{k}':action,f'phase{k}':phase,f'clock{k}':count})
    return row

def testposes():
    for i,n in durations.items():
        for tick in sorted({0,n//2,n}|({n//3,2*n//3} if i in (10,19,29,36,38,39) else set())):
            yield pose(i,tick)
