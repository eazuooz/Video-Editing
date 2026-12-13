"""Five grass experiments. Time is a fraction between spoken cue boundaries."""
import math
import grass032

ids = tuple(range(3,11))+tuple(range(13,36))
def ease(t):
    v = max(0., min(1., t))
    return v*v*(3-2*v)

def pose(i,t):
    assert i in ids and 0<=t<=1
    view=1 if i<=10 else 2 if i<=18 else 3 if i<=22 else 4 if i<=30 else 5
    a = ease((t-.08)/.84)
    stage=cards=count=group=0
    grow=zoom=turn=gust=pin=0.
    if view==1:
        grow = ease((t-.12)/.65) if i==3 else 1.
        zoom = 0. if i==3 else a if i==4 else 1.
        # Remove a class only after the viewing aid for that class has appeared.
        stage=sum(i>j or i==j and t>=.46 for j in (5,6,7))
        count=[48,40,32,20][stage] if grow else 0
    if view==2:
        zoom=a if i==16 else float(i>16)
        grow=a if i==13 else 1.
        gust=0.225
    if view==3:
        phase=(i-19+t)*2*math.pi
        gust=0.225*math.sin(phase)
        pin=float(i>=21)
    if view==4:
        cards=1 if i<27 or (i==27 and t<.3) else 2 if i==27 and t<.57 else 3
        turn=0. if i<26 else 90.*a if i==26 else 90.*(1-a) if i==27 else 180.*a if i==28 else 180.
        zoom=a if i==27 else 1-a if i==28 else 0.
        gust=.116*math.sin((i-29+t)*math.pi*2) if i>=29 else 0.
    if view==5:
        count=round(20*a) if i==31 else 20
        group=int(i>33 or i==33 and t>=.58)
    return dict(id=i,view=view,t=t,stage=stage,zoom=zoom,grow=grow,angle=turn,
                shift=gust,pin=pin,cards=cards,count=count,group=group)

def samples():
    rows=[pose(i,t) for i in ids for t in (0,.25,.5,.75,1)]
    return rows+[pose(i,t) for i,t in ((5,.459),(5,.46),(6,.459),(6,.46),(7,.459),(7,.46),
        (26,.85),(27,.29),(27,.3),(27,.57),(33,.579),(33,.58))]
def verify():
    p=grass032.test()
    assert list(p['counts'].values())==[8,8,12,20]
    assert all(pose(i,.459)['count']-pose(i,.46)['count']==n for i,n in [(5,8),(6,8),(7,12)])
    assert abs(pose(20,.25)['shift']-pose(21,.25)['shift'])<1e-6
    assert pose(20,.25)['pin']==0 and pose(21,.25)['pin']==1
    assert pose(26,1)['angle']==90 and pose(28,.5)['angle']==90
    assert [pose(33,t)['group'] for t in (.579,.58)]==[0,1]
    return dict(classes=p['counts'],partial=grass032.cull(3,8),near=11,far=3,cards=[1,3],
                tip=.225,positions=20,frames=len(samples()))
