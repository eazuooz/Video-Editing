"""One measured walk, three ways to look at foot placement, and a three-link reach."""
from math import cos, sin, pi, radians, sqrt, dist
from contact048 import leg, supported_height, chain

GAME={1,27,45}
ANKLE=.08
FWD=(1,0,0)
HIPS=((0,1.06,.10),(0,1.06,-.10))
GOALS=((-0.25,.08,.10),(.25,.28,-.10))
PLANTED=supported_height(HIPS,GOALS)
RAIL=(.43,.67,0.)
STATES=list(chain(((0,0,0),(.30,0,0),(.60,0,0),(.90,0,0)),RAIL))
assert len(STATES)==13
def view(i):
    assert i not in GAME and 2<=i<=48
    return next(n for n,end in enumerate((8,13,20,26,33,38,44,48),1) if i<=end)

def span(i):
    if i in (4,6,11,13,18,20,23,29,31,35,37,42,46):return 0,0
    if i in (2,3,8,10,24,25,38,44,48):return 0,84
    if i in (5,7,12,15,19,21,26,28,32,33,36,47):return 0,48
    return 0,30

def blend(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)

def xyz(v):
    return dict(x=round(v[0],7),y=round(v[1],7),z=round(v[2],7))

def solve(hip,goal,pole=FWD):
    r=leg(hip,goal,pole)
    return dict(hip=xyz(hip),knee=xyz(r.knee),foot=xyz(r.ankle),target=xyz(goal),miss=round(r.miss,7))

def pose(i,tick):
    v=view(i)
    last=span(i)[1]
    assert 0<=tick<=last
    u=tick/last if last else 1
    t=blend((u-.08)/.82)
    s=dict(id=i,view=v,tick=tick,t=round(t,6),yaw=0,phase=0,root=0,rise=.2,angle=0,legs=[],arm=[],passes=0)
    if v in (1,2,8):
        # Start and end use exactly the same camera and step position.
        if i in (2,3,48):
            s['phase']=round(u,6)
        if i==5:s['rise']=round(.20-.17*t,6)
        if i in (6,46,47):s['rise']=.03
        if i==7:s['rise']=round(.03+.33*t,6)
        if i==8:s['rise']=round(.36-.16*t,6)
        if i==47:s['phase']=0
        if i==48:s['rise']=.03
        if i==10:s['root']=round(-.48*(1-t),6)
        if i==9:s['root']=-.48
        s['yaw']=-9 if i in (2,3,8,48) else 0
    elif v==3:
        h=(0,.93,0)
        goal=(.23,.28,0)
        exact=solve(h,goal)
        # Demonstrate forward rotation with fixed lengths, then reverse to the goal.
        k=exact['knee']
        a0=.08
        a1=.92
        a=a0+(a1-a0)*(t if i==15 else int(i>15))
        b=-.81+.84*(t if i==15 else int(i>15))
        if i>=19:
            from math import atan2
            f=t if i==19 else 1
            a+=f*(atan2(k['x'],h[1]-k['y'])-a)
            b+=f*(atan2(goal[0]-k['x'],k['y']-goal[1])-b)
        knee=(.45*sin(a),h[1]-.45*cos(a),0.)
        foot=(knee[0]+.45*sin(b),knee[1]-.45*cos(b),0.)
        s['legs']=[dict(hip=xyz(h),knee=xyz(knee),foot=xyz(foot),target=xyz(goal),miss=round(dist(foot,goal),7))]
    elif v==4:
        s['yaw']=round(-59*(t if i==24 else int(i>24)))
        a=0 if i<25 else (pi*1.62*t if i==25 else pi*1.62*(1-t))
        s['legs']=[solve((0,.95,0),(0,.15,0),(cos(a),0,sin(a)))]
    elif v==5:
        s['yaw']=-10
        y=1.06-(1.06-PLANTED)*(t if i==32 else int(i>32))
        targets=[GOALS[0],(.25,.08+.20*(t if i==28 else 1),-.10)]
        s['rise']=round(targets[1][1]-.08,6)
        s['legs']=[solve((0,y,h[2]),f) for h,f in zip(HIPS,targets)]
    elif v==6:
        ramp=18
        s['angle']=round(ramp*(t if i==36 else int(i>36)),5)
        lift=.24*sin(pi*t) if i==38 else 0
        x=-.32+.68*t if i==38 else 0.
        slope=sin(radians(ramp))/cos(radians(ramp))
        h=(0,.85,0)
        goal=(x,.12+x*slope+lift,0)
        if i in (37,38):
            h=(-.14+.27*(t if i==38 else 0),.78,0)
            s['legs']=[solve((h[0],h[1],.12),(.07,.12+.07*slope,.12)),solve((h[0],h[1],-.12),goal)]
        else:s['legs']=[solve(h,goal)]
    else:
        # Each half-pass is a distinct length-preserving configuration.
        step={39:0,40:0,41:int(t>=.43),42:1,43:1+int(t>=.44),44:min(12,2+int(u*11))}[i]
        s['arm']=[xyz(p) for p in STATES[step][1]]
        s['passes']=step
        s['yaw']=-13
    return s

def testposes():
    for i in range(2,49):
        if i in GAME:continue
        n=span(i)[1]
        for k in sorted({0,n//2,n,*([n//4,n*3//4] if n>=48 else []),*(range(0,85,4) if i==44 else [])}):
            yield pose(i,k)
