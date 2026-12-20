"""Compare rendered warehouse traces with the Python experiment and projected landmarks."""
from math import cos, isclose, radians, sin

import score137 as score
import hearing137 as model


def project(row,x,y,z):
    a,b,width,angle=score.camera(row)
    scale=1080/width
    theta=radians(angle)
    return 540+(x-a)*scale,540-((z-b)*sin(theta)+y*cos(theta))*scale


def landmarks(row):
    v=row['view']
    s=score.frame(row)
    g,d,n,e=(s[k] for k in ('guard','delivery','nut','lastEvent'))
    points={}
    # Close-ups deliberately crop the other side of the warehouse.
    if v not in (2,14,15,16):
        points[3]=project(row,g['x'],.19,g['z'])
    if v not in (10,16,18):
        a=radians(d['yaw'])
        points[4]=project(row,d['x'],.19,d['z'])
        points[2]=project(row,d['x']-.029*sin(a),.35,d['z']-.029*cos(a))
    if n:
        points[11]=points[23]=project(row,n['x'],n['y'],n['z'])
    if e and v!=10:
        x,z=e['source']
        points[10]=project(row,x,.024,z)
    return points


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
    scale=1080/score.camera(row)[2]
    for tag,(x,y) in landmarks(row).items():
        half={2:.21,3:.285,4:.285,10:.56,11:.095,23:.19}[tag]*scale
        assert 28+half<x<1052-half and 150+half<y<930-half,(row,tag,x,y,half)
    assert 0<=want['edges']<=max(0,want['distance'])
    return want


def assess(row,i,trace,report_model):
    v=row['view']
    trial=report_model['trials'][score.name(row)]
    want=expected(row)
    if want['remembered']:
        assert trial['source']==want['source'] and trial['heard']==bool(want['heard'])
        assert trial['route']==[want['route'][j:j+2] for j in range(0,len(want['route']),2)]
    compare(trace['pose'],row)
    compare(trace['state'],want,'state')
    compare([trace[k] for k in ('cx','cz','span','elevation')],list(score.camera(row)),'camera')
    compare(trace['seconds'],row['clock']/model.HZ,'seconds')
    assert trace['frame']==i and trace['parcels']==1 and trace['orientation'] in (-1,1)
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
        frac={2:.009,3:.025,4:.017,10:.070,11:.006,23:.006}[tag]
        area(tag,int(frac*scale*scale))
        u=(trace['left'][tag]+trace['right'][tag]+1)/2
        w=(trace['top'][tag]+trace['bottom'][tag]+1)/2
        eps={2:.09,3:.105,4:.153,10:.065,11:.035,23:.02}[tag]*scale+2
        dx=dy=eps
        if tag==10:
            # A passing cart can hide one of the four ticks on the gold
            # location mark. Keep the perpendicular axis tightly registered.
            for cart in ('guard','delivery'):
                a,b=want[cart]['position']
                sx,sz=want['source']
                if b==sz and .15<abs(a-sx)<.86:
                    dx+=.065*scale
                if a==sx and .15<abs(b-sz)<.86:
                    dy+=.065*scale
        check(abs(x-u)<dx and abs(y-w)<dy,'Projection',tag,u,w,round(x,2),round(y,2))
    for tag in {2,3,4,10,11,23}-set(pts):
        area(tag,0,False)
    if 3 in pts:
        area(9,60)
    for body,tire,mark in ((3,5,7),(4,6,8)):
        if body in pts:
            check(safe[tire]+safe[mark]>=.0025*scale**2,'Wheel tread',body,safe[tire],safe[mark])
    if v==2:
        area(17,1000,whole=False)
    if v==13:
        area(15,120)
    if v in (7,13):
        area(16,400)
    if v in (7,8,9,11,12,13,17):
        area(14,2500,whole=False)
        area(22,100)
    if want['emitted'] and 10 in pts:
        area(21,70)
    else:
        area(21,0,False)
    if v in (3,4,5,6,7,8,9,11,12,13,17):
        lack=max(0,want['distance']-want['reach'])
        count=want['edges']
        area(12,250*max(count-lack,0),count>lack)
        area(13,180*min(count,lack),bool(count and lack))
    if v in (16,18) and row['clock']>=150:
        area(19,350)
    return dict(frame=i,id=row['id'],view=v,clock=row['clock'],case=score.name(row),
                state=trace['state'],landmarks={str(t):list(p) for t,p in pts.items()},
                visible=safe[1:]),flags


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Orientation changed')
    def same(a,b):
        return hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']
    for i,v in score.VIEWS.items():
        if score.VIEWS.get(i+1)==v or i in (35,44):
            if not same((i,60),(i+1,0)):
                flags.append([i,'Discontinuous shared boundary'])
    for a,b,label in ((6,7,'Seam'),(10,11,'Ruler'),(14,17,'Reach'),
                      (17,20,'Delivery speed'),(23,24,'Detour'),(26,29,'Detection'),
                      (30,31,'Pivot'),(31,32,'Drive'),(33,34,'Door crossing'),
                      (36,38,'Arrival'),(28,40,'Closed door'),(43,44,'Launch'),
                      (45,46,'Impact'),(48,49,'Roll'),(54,55,'Investigate')):
        if same((a,60),(b,60)):
            flags.append([a,b,label])
    def state(i):
        return trace[ids[i,60]]['state']
    for v,tag in ((2,8),(10,7)):
        frames=[t for t in trace if t['pose']['view']==v]
        if not any(t['safe'][tag]>50 for t in frames):
            flags.append([v,'No visible rotating tire marker'])
    trials=(14,17,20,26,29,41,53)
    measured=dict(distance=[state(i)['distance'] for i in trials],
                  reach=[state(i)['reach'] for i in trials],heard=[state(i)['heard'] for i in trials],
                  seam=[state(i)['emitted'] for i in (6,7,8)],
                  throughDoor=state(34)['guard']['position'],guardAtSeam=state(38)['guard']['position'],
                  delivery=state(38)['delivery']['position'],
                  landing=[state(i)['emitted'] for i in (45,46,48)],
                  target=state(49)['target'],rest=state(49)['nut'][:3],
                  guardAtImpact=state(55)['guard']['position'])
    compare(measured,dict(distance=[6,6,6,10,10,-1,6],reach=[4,8,12,8,12,12,8],
                          heard=[0,1,1,0,1,0,1],seam=[0,1,0],throughDoor=[0.,2.],
                          guardAtSeam=[3.,0.],delivery=[3.,-3.],landing=[0,1,0],
                          target=[1,2],rest=[.4,.08,2.8],guardAtImpact=[1.,2.]),'examples')
    return measured
