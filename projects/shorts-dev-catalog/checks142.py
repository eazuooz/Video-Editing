"""Compare rendered warehouse traces with the Python experiment and projected landmarks."""
from math import cos, isclose, radians, sin

import score142 as score
import mask142 as model


def project(row,x,y,z):
    a,b,width,angle=score.camera(row)
    scale=1080/width
    theta=radians(angle)
    return 540+(x-a)*scale,540-((z-b)*sin(theta)+y*cos(theta))*scale


def compare(actual,want,key='reading'):
    if isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),(key,actual,want)
        for k,v in want.items():
            compare(actual[k],v,key+'.'+k)
    elif isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),(key,actual,want)
        for j,v in enumerate(want):
            compare(actual[j],v,f'{key}[{j}]')
    elif type(want)==float:
        assert type(actual) in (int,float) and isclose(actual,want,abs_tol=.00012),(key,actual,want)
    else:
        assert type(actual)==type(want) and actual==want,(key,actual,want)


def landmarks(row):
    s=score.expected(row)
    x=s['x']
    pts={2:project(row,x-1.25,.47,0),3:project(row,x+1.25,.47,0)}
    if s['skin']!=3:
        pts[4+s['skin']]=project(row,x,.13 if s['skin']==2 else .47,0)
    if row['view']>2:
        for slot in range(1,6):
            h=.30 if slot==3 or (slot==2 and s['broken']) else .55
            pts[10+slot]=project(row,-.375+(slot-3)*1.39,h,2.36)
    return pts


def expected(row):
    want=score.expected(row)
    scale=1080/score.camera(row)[2]
    for tag,(x,y) in landmarks(row).items():
        pad=.548*scale
        assert 28+pad<x<1052-pad and 150+pad<y<930-pad,(row,tag,x,y)
    return want


def assess(row,i,trace,report_model):
    want=expected(row)
    assert report_model['hz']==60 and report_model['commitTick']==90 and report_model['breakTick']==72
    compare(trace['pose'],row)
    compare(trace['state'],want,'state')
    compare([trace[k] for k in ('cx','cz','span','elevation')],list(score.camera(row)),'camera')
    compare(trace['seconds'],row['clock']/model.FPS,'seconds')
    assert trace['frame']==i and trace['parcels']==2+int(want['skin']==1) and trace['orientation'] in (-1,1)
    pixels,safe=trace['pixels'],trace['safe']
    assert sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(len(trace[k])==32 for k in ('pixels','safe','left','right','top','bottom'))
    assert all(0<=s<=p for s,p in zip(safe,pixels))
    flags=[]
    def check(ok,*msg):
        if not ok:
            flags.append([i,*msg])
    def area(t,minimum,visible=True,whole=True):
        if not visible:
            check(pixels[t]==0,'Unexpected surface',t,pixels[t])
            return
        check(safe[t]>=minimum and (not whole or safe[t]==pixels[t]),
              'Visibility',t,safe[t],pixels[t],minimum)
    scale=1080/score.camera(row)[2]
    pts=landmarks(row)
    for tag,(x,y) in pts.items():
        area(tag, int((.019 if tag==13 else .065)*scale**2))
        u=(trace['left'][tag]+trace['right'][tag]+1)*.5
        w=(trace['top'][tag]+trace['bottom'][tag]+1)*.5
        check(abs(x-u)<.14*scale+2 and abs(y-w)<.19*scale+2,'Location',tag,u,w,x,y)
    for tag in (4,5,6):
        if tag not in pts:
            area(tag,0,False)
    area(7,420,bool(want['reveal']))
    if want['skin']==3:
        area(9,240)
    shelf=row['view']>2
    for slot in range(1,6):
        area(15+slot,1600,shelf)
    area(21,150,shelf and row['focus']!=0)
    area(22,100,shelf and want['saved']==2)
    return dict(frame=i,view=row['view'],id=row['id'],tick=row['tick'],state=trace['state'],
                landmarks={str(k):v for k,v in pts.items()},visible=safe[1:]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Image axes changed')
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    def state(i,t=60):
        return trace[ids[i,t]]['state']
    for i in score.VIEWS:
        if score.VIEWS.get(i+1)==score.VIEWS[i]:
            if score.pose(i,60)['focus']==score.pose(i+1,0)['focus'] and image(i,60)!=image(i+1,0):
                flags.append([i,'Changed shared boundary'])
    # Both selection policies see the same challenge until the commit.
    if image(46,60)!=image(49,60) or image(47,60)==image(50,60):
        flags.append('Stale and rechecked results must separate at confirmation')
    for i in (3,6,10,29,31,36,37,42,47,51,53):
        if image(i,0)==image(i,60):
            flags.append([i,'No visible change'])
    measured=dict(eligible=[state(i)['allowed'] for i in (29,33,41,42)],
                  looks=[state(i)['skin'] for i in (5,31,36,47,50,51)],
                  shown=[state(i)['reveal'] for i in (5,6,52,53)])
    compare(measured,dict(eligible=[[1,2,3,4,5],[1,3,4,5],[1,2],[1]],
                          looks=[1,2,3,2,0,1],shown=[0,1,0,1]))
    return measured
