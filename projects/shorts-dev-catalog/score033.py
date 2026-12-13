"""Pose timing and an independent count of exposed faces for five studies."""
from mesh033 import make
from stage033 import verify_rows,surface_rows

groups={1:range(3,9),2:range(11,16),3:range(16,26),4:range(28,33),5:range(33,40)}
views={k:j for j,lines in groups.items() for k in lines}
def pose(i,t):
    assert 0<=t<=1
    return dict(id=i,view=views[i],t=t)
def samples():
    return [pose(i,t) for i in views for t in (0,.25,.5,.75,1)]+[pose(i,t) for i in (8,30,37) for t in (.499,.501)]
def verify():
    model=make()
    checks=verify_rows(model,list(surface_rows(model)))
    assert checks['quads']==198 and model['curve']['ring'][6]==model['curve']['arc'][0]
    return dict(frames=len(samples()),checks=checks)
def expected(s):
    i,t=s['id'],s['t']
    if i<=4:return 'plane',9,0
    if i==5:return 'layers',162,0
    if i<=8:return ('hollow',58,5) if i==8 and t>=.5 else ('stack',54,1)
    if i<=15:
        split=i==11 and t>.06 or i==12 or i==13 and t<.94
        return ('separated',12,0) if split else ('pair',10,0)
    if i<=25:return 'slice',36 if i>=23 else 0,0
    if i<=29:return 'bundles',0,0
    if i<=32:return ('rightGone',6,1) if i>=31 or i==30 and t>=.5 else ('leftRight',10,5)
    if i==33 and t>.06 or i==34 or i==35 and t<.94:return 'loose',48,0
    return ('seven',24,3) if i>=38 or i==37 and t>=.5 else ('eight',24,3)
