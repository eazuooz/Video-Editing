"""Independent state, orthographic placement and visible-pixel checks for episode 133."""
from math import cos, isclose, radians, sin

import score133 as score
import wait133 as model

VIEW=(1.2,-.42,4.5,40.)
SIN,COS=sin(radians(40)),cos(radians(40))


def project(x,y,z):
    return 540+240*(x-VIEW[0]),540-240*((z-VIEW[1])*SIN+y*COS)


def landmarks(row):
    s=score.frame(row)
    x,y,z=s['body']
    a=radians(s['wheelDegrees'])
    return {2:project(*s['box']),4:project(x,y,z-.283),
            5:project(*s['grips'][0]),6:project(*s['grips'][1]),
            15:project(x+.149*cos(a),y+.149*sin(a),z-.291)}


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


def expected(row):
    want=score.expected(row)
    for tag,(x,y) in landmarks(row).items():
        assert 80<x<1000 and 205<y<672,(row,tag,x,y)
    return want


def assess(row,i,trace,report_model):
    assert report_model['cases'][score.name(row)]==model.summary(score.name(row))
    want=expected(row)
    compare(trace['pose'],row)
    compare(trace['state'],want,'state')
    compare([trace[k] for k in ('cx','cz','span','elevation')],list(VIEW),'camera')
    compare(trace['seconds'],row['clock']/model.HZ,'seconds')
    assert trace['frame']==i and trace['parcels']==1 and trace['orientation'] in (-1,1)
    pixels,safe=trace['pixels'],trace['safe']
    assert sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(len(trace[k])==32 for k in ('pixels','safe','left','right','top','bottom'))
    flags=[]
    def check(ok,*message):
        if not ok:
            flags.append([i,*message])
    def show(tag,area,visible=True):
        check((safe[tag]>=area and pixels[tag]==safe[tag]) if visible else pixels[tag]==0,
              'Visibility',tag,safe[tag],pixels[tag],area if visible else 0)
    def center(tag,x,y,dx=2,dy=2):
        a=(trace['left'][tag]+trace['right'][tag]+1)*.5
        b=(trace['top'][tag]+trace['bottom'][tag]+1)*.5
        check(abs(a-x)<=dx and abs(b-y)<=dy,'Projection',tag,a,b,round(x,2),round(y,2))
    assert all(0<=s<=p for s,p in zip(safe,pixels))
    for tag,area in ((2,1900),(3,3200),(4,2600),(5,220),(6,220),(7,45000),(15,90),(27,150)):
        show(tag,area)
    for tag,(x,y) in landmarks(row).items():
        dx,dy={2:(15,20),4:(3,10),5:(6,11),6:(6,11),15:(3,3)}[tag]
        center(tag,x,y,dx,dy)
    for t in range(2,32):
        if pixels[t]:
            check(150<=trace['top'][t]<=trace['bottom'][t]<856,'Text clearance',t)
    chart=row['tested']>=0
    for j in range(8):
        show(16+j,1900,chart)
        if chart:
            center(16+j,120+120*j,778)
    runs=want['launches']
    for tag,count,lo,hi in ((28,runs.count(-1),3500,4600),(29,runs.count(32),3500,4600),
                            (30,sum(t>32 for t in runs),1850,2600)):
        check(lo*count<=safe[tag]==pixels[tag]<=hi*count,'Chart ink',tag,count,safe[tag])
    for tag,area in ((8,2500),(9,4600*row['slots']),(12,11000),(13,7400)):
        show(tag,area,not chart)
    if not chart:
        center(8,136,779)
        center(9,372,779)
        center(13,930,779)
        check((trace['right'][9]-trace['left'][9]+1)==(98 if row['slots']==1 else 206),
              'Waiting slot count',row['slots'])
    for cmd in (0,1):
        queued=cmd in want['pending'] and not chart
        show(10+cmd,4200,queued)
        if queued:
            center(10+cmd,372 if row['slots']==1 else 318+108*want['pending'].index(cmd),779)
    for tag,area,test in ((14,650,want['rejected']!=0),(24,740,want['active']>=0),
                          (25,720,row['start']>0),(26,3000,want['expired']>=0),
                          (31,6000,want['pressed']>=0)):
        show(tag,area,test and not chart)
    return dict(frame=i,id=row['id'],view=row['view'],clock=row['clock'],case=score.name(row),
                state=trace['state'],landmarks={str(t):list(p) for t,p in landmarks(row).items()},
                visible=safe[1:]),flags


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Orientation changed')
    def same(a,b):
        return hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']
    for i,v in score.VIEWS.items():
        if score.VIEWS.get(i+1)==v or i==35:
            if not same((i,60),(i+1,0)):
                flags.append([i,'Discontinuous shared boundary'])
    for a,b,label in ((3,5,'Fold'),(6,12,'Ignore or retain'),(10,11,'Roll'),
                      (17,20,'Tap twice'),(20,23,'Single with memory'),
                      (26,28,'Expiry or use'),(31,32,'Stale tap'),(34,35,'First dispatch'),
                      (36,37,'Second dispatch'),(38,41,'Slot capacity'),
                      (43,44,'Expiry during roll'),(45,48,'Before or at gate')):
        if same((a,60),(b,60)):
            flags.append([a,b,label])
    def state(i):
        return trace[ids[i,60]]['state']
    measured=dict(stowedAtReady=state(5)['stowed'],expired=state(26)['expired'],
                  boundary=state(28)['started'],both=state(34)['pending'],
                  remaining=state(35)['pending'],handoff=[state(37)['arrived'],state(37)['started']],
                  lanes=[state(i)['lane'] for i in (38,41,44,47,50)],
                  table=[state(i)['launches'] for i in (17,20,23)])
    compare(measured,dict(stowedAtReady=1,expired=0,boundary=0,both=[0,1],
                         remaining=[1,-1],handoff=[0,1],lanes=[2,1,1,0,1],
                         table=[[-1]*7+[32],[-1]*4+[32,33,34,32],[-1]*3+[32]*5]),'examples')
    return measured
