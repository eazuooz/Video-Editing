"""Seven deterministic racing experiments. World units map to a 16.2 unit orthographic camera."""
from math import radians,cos,sin
from lobby044 import expected,change,report

ranges=[(2,8),(9,13),(15,19),(20,26),(28,34),(35,39),(40,46)]
def view(i):
    for j,(a,b) in enumerate(ranges,1):
        if a<=i<=b:return j
    raise ValueError(i)

def span(i):
    view(i)
    return 0,{2:44,3:40,4:36,6:22,7:28,8:22,11:38,12:20,16:32,18:38,19:38,
              22:32,24:32,25:36,26:24,30:32,32:28,33:40,34:38,
              35:32,37:26,38:34,39:42,41:54,42:32,43:42,46:24}.get(i,0)

def positions(i,u):
    v=view(i)
    if v in [1,2]:
        # The first row is the 2v2 illustration. The red car is a separate ping test.
        row=1.15
        lane={2:row-3.9*(1-u),3:row+2.45*u,4:-6.1+3*u,5:-3.1,
              6:-3.1,7:-3.1,8:-3.1,9:-6.3,10:-6.3,11:-6.3+3.2*u,12:-3.1,13:-3.1}[i]
        return (-5.1,lane if i<=3 else row,5.1,lane)
    if v==3:
        gap=0 if i<18 else u*100 if i==18 else 100+u*300
        return (-4.6,3, -4.6+gap*.023, -4+expected(gap)*14)
    if v==4:
        change_at=[change(x,.75,20) for x in (1,.5,0)]
        lane=0 if i<24 else 1 if i==24 else 2
        val=change_at[lane]*(0 if i<22 else u if i in (22,24,25) else 1)
        z=3.95-lane*3.95
        return (1.7,z,1.7+.42*val,z)
    if v==5:
        move=u if i==33 else (1-2*u) if i==34 else 0
        return (2.7*move,2.5,.7*move,-2.5)
    if v==6:
        z=(-3+3*u if i==35 else 1.6*u if i==38 else 1.6 if i==39 else 0)
        return (-5.05,z,-1.75,z)
    top=3.36
    low=-3.36
    if i==46:return (1.7,top,1.7,low)
    a=0 if i<41 else u if i==41 else 1
    b=0 if i<43 else u if i==43 else 1
    return (5.1,top-1.85+3.0*a,5.1,low-1.85+3.0*b)

def pose(i,tick):
    _,steps=span(i)
    assert 0<=tick<=steps
    t=tick/max(steps,1)
    u=t*t*(3-2*t)
    x,z,x2,z2=[round(k*10000)for k in positions(i,u)]
    return dict(id=i,view=view(i),tick=tick,x0=x,y0=z,x1=x2,y1=z2,local=round(u*10000))

def screen(x,z,y=.82):
    a=radians(54)
    return (540+x*1080/16.2,540-(sin(a)*z+cos(a)*y)*1080/16.2)

def anchors(s):
    return (*screen(s['x0']/1e4,s['y0']/1e4),*screen(s['x1']/1e4,s['y1']/1e4))

def testposes():
    for a,b in ranges:
        for i in range(a,b+1):
            n=span(i)[1]
            for t in sorted({0,n//2,n,*([n//4,3*n//4] if i in (3,11,18,19,25,33,34,41,43) else [])}):
                yield pose(i,t)

def verify():
    metrics=report()
    assert [metrics[k]['second'] for k in ('strict','widened')]==[25,10]
    assert metrics['change']==[5,-5,-15]
    assert all(75<x<1010 for s in testposes() for x in anchors(s))
    assert positions(19,0)==positions(18,1)
    assert positions(22,1)==positions(23,0)
    assert positions(34,0)==positions(33,1)
    assert positions(43,1)==positions(45,0)
    return len(list(testposes()))
