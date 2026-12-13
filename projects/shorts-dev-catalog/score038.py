"""Time is local to each spoken cue. Match the same measured poses in the test and master."""
from cloud038 import trial
from math import exp,dist,cos,sin,pi
physics=trial()
def scene(i):
    if i in (1,2,3,13,21,46):return 0
    return 1+sum(i>k for k in (14,20,29,36,45,50))

def pose(i,tick):
    assert 1<=i<=60 and scene(i) and tick in range(101)
    return dict(view=scene(i),id=i,tick=tick)

def testposes():
    sweeps={4,5,6,7,9,10,11,12,14,15,16,17,18,19,20,22,23,24,26,27,28,29,
            30,32,33,34,35,36,37,38,39,40,41,42,43,44,45,47,48,49,50,51,53,55,57,59,60}
    for i in range(1,61):
        if not scene(i):continue
        for t in ([0,50,100] if i in (6,19,20,26,33,34,36,40,43,44,45,49,51,55,60)
                  else [0,100] if i in sweeps else [50]):
            yield pose(i,t)

def measured(s):
    i=s['id'];u=s['tick']/100
    p=u*u*(3-2*u)
    shift=2*(p if i==9 else 1 if i==10 else 1-p if i==11 else p if i==12 else 1 if i==14 else 0)
    probe=.30+.66*(p if i==26 else int(i>26))
    goal=min((dist((probe,.50),c),k)for k,c in enumerate(physics['points']))[1]
    row=0 if i<=44 else 1
    done=min(6,int(p*7))if i in (40,41,43,44,45)else 6 if i in (50,60)else 0
    value=physics['rays'][row]['transmission'][done-1]if done else 1
    return [540-90*shift,540-9*shift,goal,done,value]

if __name__=='__main__':
    print(len(list(testposes())),[measured(pose(i,100)) for i in [9,26,44,45]])
