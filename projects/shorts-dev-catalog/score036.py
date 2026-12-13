"""036. Model the two choices, landmark visibility, reward and one shared bridge in metres."""
import math


def state(view,tick):
    end={1:180,2:360,3:360,4:420}
    assert view in end and 0<=tick<=end[view] and int(tick)==tick
    def ramp(a,b):return round(min(1,max(0,(tick-a)/(b-a))),6)
    params=dict(view=view,tick=tick,flag=0,tree=0,light=0,bird=-1,reward=0,split=0,merge=0,walk=0)
    if view==1:
        params.update(flag=0 if tick<90 else -1 if tick<135 else 1,walk=ramp(0,65))
    if view==2:
        params.update(tree=int(tick>=180),walk=ramp(0,154),light=int(220<=tick<270),
                      bird=ramp(282,350) if tick>=282 else -1)
    if view==3:
        params.update(tree=1,reward=0 if tick<80 else 1 if tick<175 else 2 if tick<305 else 3,
                      walk=ramp(204,296))
    if view==4:
        params.update(split=ramp(50,112) if tick<180 else 0,merge=int(tick>=180),
                      walk=ramp(190,367))
    return params


def pilot_rows():
    poses={1:[0,17,36,58,65,89,90,134,135,180],
           2:[0,24,55,71,126,154,179,180,219,220,269,270,281,282,291,304,316,329,342,360],
           3:[0,79,80,126,174,175,203,204,217,243,267,286,304,305,347,360],
           4:[0,49,50,70,98,112,170,179,180,190,204,221,241,267,290,303,316,327,345,367,390,420]}
    return [state(d,t)for d,ts in poses.items()for t in ts]


def branch(x,z):
    return x*5*math.sin(math.pi*max(0,min(16,z))/16)


def check_route():
    count=0
    for n in range(161):
        z=n/10
        assert abs(branch(-1,z)+branch(1,z))<1e-6
        if n:
            count+=math.hypot(.1,branch(1,z)-branch(1,z-.1))
    assert abs(branch(1,16))<1e-6 and branch(1,8)==5
    assert state(1,89)['flag']==0 and state(1,90)['flag']==-1 and state(1,135)['flag']==1
    for t in range(361):
        p=state(2,t)
        assert not (p['light'] and p['bird']>=0)
    assert all(0<=state(4,t)['walk']<=1 for t in range(421))
    assert all(state(4,t)['split']==0 for t in range(180,421))
    return round(count,4)
