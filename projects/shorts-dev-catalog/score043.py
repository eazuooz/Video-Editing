"""Controllable wave components. Phase offsets are measured in turns."""
def view(i):
    for j,(start,stop) in enumerate([(2,7),(8,14),(16,21),(22,30),(31,34),(36,40)],1):
        if start<=i<=stop:return j
    raise ValueError(i)

# Primary phase, secondary phase, lateral factor, camera elevation, amplitude / blend
def state(i,u):
    if i<=7:
        turns={2:u*.25-.25,3:.25*u,4:.25+.75*u,5:u,6:2*u,7:u}
        return turns[i],0,0,7,.6 if i<5 else (.6+.4*u if i==5 else 1)
    if i<=14:
        b={8:1,9:1,10:1,11:1,12:1+.5*u,13:1.5,14:1.5+.5*u}
        return (.5+.5*u if i==9 else .5*u if i==8 else 1),b[i],0,(7+23*u if i==14 else 7),(.5*u if i==10 else 0 if i in (8,9) else .5)
    if i<=24:
        return (u if i in (16,17,23,24) else 0),0,(.78 if i>21 else .32+.46*u if i==21 else .32*u if i==20 else 0),(30-23*u if i==16 else 7),1
    if i<=32:
        t={25:u,26:1+u,27:2,28:2,29:2,30:2+.5*u,31:2.5+.5*u,32:3+u}[i]
        return t,1.25*t,.55,(16 if i<27 else 16+74*u if i==27 else 90),(u if i==25 else 1)
    return {33:4,34:4+u,36:5+.5*u,37:5.5+.5*u,38:6+u,39:7+.6*u,40:7.6+.6*u}[i],0,(.55-.11*u if i==33 else .44),(90 if i<36 else 90-58*u if i==36 else 32), (u if i==33 else 1)

def span(i):
    view(i)
    return 0,{9:20,10:20,11:0,12:24,13:0,14:44,18:0,19:0,20:28,21:32,22:0,27:60,28:0,29:0,33:52,6:68,23:56}.get(i,40)

def pose(i,tick):
    _,n=span(i)
    assert 0<=tick<=n
    a,b,q,el,j=[round(k*10000)for k in state(i,tick/max(1,n))]
    return dict(id=i,view=view(i),tick=tick,x0=a,y0=b,x1=q,y1=el,local=j)

def testposes():
    for i in range(2,41):
        if i in (15,35):continue
        n=span(i)[1]
        for t in sorted({0,n//2,n,*([n//4,3*n//4] if i in (6,21,23,27,33,40) else [])}):
            yield pose(i,t)
