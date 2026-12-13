"""042 teaching clock. x is the ball, y is the far paddle. Each unit = 10000."""
from rollback042 import simulate
from math import floor

retry=simulate()
partial=simulate(delay=2)
wait=simulate(delay=3)
assert [r['recomputed'] for r in (retry,partial,wait)]==[3,1,0]
assert [r['simulated'] for r in (retry,partial,wait)]==[5,3,2]
known=retry['correct']
guess=retry['previous']
assert guess==simulate(changed=False)['correct'][:6]
assert partial['previous']==guess[:4] and wait['previous']==guess[:3]

def path(history,t):
    a=history[floor(t)]
    b=history[min(floor(t)+1,len(history)-1)]
    u=t-floor(t)
    return (a.ball+(b.ball-a.ball)*u,a.paddle+(b.paddle-a.paddle)*u)

def true(t):return path(known,t)
def predicted(t):return path(guess,t)

def linear(a,b,x):return a+(b-a)*min(1,max(x,0))

def view(i):
    if i in range(2,8):return 1
    if i in range(8,15):return 2
    if i in range(16,22):return 3
    if i in range(22,31):return 4
    if i in range(31,35):return 5
    if i in range(36,41):return 6
    raise ValueError(i)

# Time is slowed down for the explanation. Presentation-only step 34 is a cut.
def stage(i,u):
    local=0
    if i<=3:
        a=b=true(0)
    elif i==4:
        a=b=true(2*u)
    elif i<=7:
        t=2+u if i==5 else 3 if i==6 else 3+2*u
        a,b=true(t),predicted(t)
    elif i==8:
        a,b=true(5),predicted(5)
    elif i==9:
        a=b=true(2*u)
    elif i<=11:
        a=b=true(2)
    elif i==12:
        a=b=true(2+3*u)
    elif i<=14:
        local=linear(0,1,(u-.7)/.3) if i==13 else 1
        a=b=true(5)
    elif i<=20:
        local=min(1,4*u) if i==16 else 1
        t=2 if i<=18 else 2+u if i==19 else 3+2*u
        a=b=predicted(t)
    elif i==21:
        a=b=predicted(2+3*u)
    elif i<=24:
        a=true(5)
        b=(5,u) if i==24 else predicted(5)
    elif i==25:
        a=(5,1)
        b=predicted(5)
    elif i==26:
        a=(5,1)
        b=true(2) if u>=.5 else predicted(5)
    elif i<=30:
        a=(5,1)
        b=true(min(5,i-25+u))
    elif i==31:
        a=b=predicted(5)
    elif i<=34:
        a=true(2+3*u if i==32 else 5)
        b=true(5) if i==34 and u>=.5 else predicted(5)
    elif i==36:
        a=b=true(2)
    elif i==37:
        a=b=predicted(2+3*u)
    elif i==38:
        a=predicted(2+3*u)
        b=predicted(2+max(0,3*u-2))
    elif i==39:
        a=true(2+3*u)
        b=true(2+u)
    else:
        a=true(5+2*u)
        b=true(3+2*u)
    return (*a,*b,local)

def span(i):
    view(i)
    return 0,{4:28,5:16,7:32,9:28,12:48,13:30,16:20,19:16,20:32,21:45,24:16,26:2,27:16,28:16,29:16,32:42,34:2,37:45,38:45,39:45,40:32}.get(i,0)

def pose(i,tick):
    _,n=span(i)
    assert 0<=tick<=n
    x,y,z,w,local=[round(k*10000)for k in stage(i,tick/max(1,n))]
    return dict(id=i,view=view(i),tick=tick,x0=x,y0=y,x1=z,y1=w,local=local)

def testposes():
    for i in range(2,41):
        if i in (15,35):continue
        n=span(i)[1]
        for t in sorted({0,n//2,n,*([n//3,2*n//3] if n%3==0 else [])}):
            yield pose(i,t)
