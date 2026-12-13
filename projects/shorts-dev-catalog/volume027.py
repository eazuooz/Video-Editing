"""Test 027's controls without rendering or claiming a game's internal implementation."""
from decisions import *
from collections import deque
from math import cos, exp, radians, isclose
def reachable(gap):
    # Side walls and a solid central partition. One opening can be switched on.
    todo=deque([(-3,2,0)])
    distance={todo[0]:0}
    while todo:
        x,y,z=todo.popleft()
        for u,v,w in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]:
            cell=a,b,c=x+u,y+v,z+w
            if max(abs(a),abs(c))>4 or not 0<=b<=5 or cell in distance:continue
            if a==0 and not (gap and b==2 and c==0):continue
            distance[cell]=distance[x,y,z]+1
            todo.append(cell)
    return distance

def sample(cells,side,background=1):
    # Equal unit lengths. A constant source term illustrates in-scattering separately.
    value=background
    for depth in cells:
        transmission=exp(-depth)
        value=value*transmission+side*(1-transmission)
    return round(value,6)
def test():
    straight=[round(abs(cos(radians(t))),6)for t in [0,30,60,90]]
    assert straight[0]==1 and straight[-1]==0 and min(straight)>=0
    sealed,open_=reachable(False),reachable(True)
    assert not any(x>=0 for x,_,_ in sealed)
    assert open_[3,2,0]==6 and len(sealed)==216 and len(open_)==433
    assert [p for p in open_ if p[0]==0]==[(0,2,0)]
    a=sample([.35],0);b=sample([.35]*3,0);c=sample([.35]*3,.45)
    assert b<a and c>b and isclose(b,exp(-1.05),abs_tol=.000001)
    assert sample([0]*3,.45)==1
    # Empty corridor on one world axis. The other sightline crosses two dense cells.
    paths=[[(x,2,x*m)for x in [-1,0,1]]for m in [0,1]]
    lines=[sample([0 if z==0 else .35 for x,y,z in line],0)for line in paths]
    assert paths[0][1]==paths[1][1] and lines[0]==1 and lines[1]<1
    return dict(angle=[0,30,60,90],fixedWidth=straight,facingWidth=[1]*4,
        connected=[len(sealed),len(open_)],stepsToOpposite=open_[3,2,0],
        windowThroughOne=a,windowThroughThree=b,withSideLight=c,opening=lines,
        model='Unit-depth samples and a constant incident term. Grid connectivity is separate from airflow.')
if __name__=='__main__':
    draft=planpath(27)
    assert sha(draft)=='65c5bf625c78d7e0e58706cbe8b7d4ac0ff443e65918d55b436aeee325b39279'
    info=read(P/'trials/027-input.json')
    assert info['sourceTrial']==sha(P/'trials/027-reference-listening.json')
    assert info['checks']==check(27,read(draft),inventory())
    asset,=locate('Unity','005/EA01_Props_Campfire_02.fbx')
    r=dict(n=27,plan=sha(draft),method=sha(Path(__file__)),asset=asset,assetSha=sha(R/asset),
           test=test(),locked=False,unityTrial=False,gameplayObserved=False,humanApproved=False)
    f=P/'trials/027-volume-test.json'
    if not f.exists():store(f,r)
    assert read(f)==r
    print(sha(f),r['test'])
