"""197. Physical gate ownership, camera, body clipping and visible light tests."""
import math
import gate197 as model
import score197 as score


def compare(actual,want,field='reading'):
    if isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),field
        for a,b in zip(actual,want):
            compare(a,b,field)
    elif isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),field
        for k,v in want.items():
            compare(actual[k],v,k)
    elif type(want)==float:
        assert type(actual) in (float,int) and math.isclose(actual,want,abs_tol=.0002),(field,actual,want)
    else:
        assert type(want)==type(actual) and want==actual,(field,actual,want)


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Different gate experiment')
    return score.state(row)


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    r=score.state(row)
    assert sum(r['lengths'])==120 and sum(r['counts'])==6
    assert r['owner']==('B' if r['centre']>=0 else 'A')
    assert r['stopped']==(row['width']<140 and row['clock']>=36)
    assert abs(math.hypot(*r['velocity'])-(0 if r['stopped'] else 3))<1e-6
    assert r['fits']==(r['clearance']>=0)
    if row['rider']:
        assert not row['fixedView'] and row['width']==200
        compare(r['riderEye'],r['virtualEye'] if r['owner']=='B' else r['sourceEye'])
        compare(r['beacon'][:2],[540.,380.])
    if row['fixedView']:
        compare(r['beacon'][:2],[540.,380.])
    if not row['fixedView'] and not row['rider']:
        aim=model.sight(row['eyeCm']/100)
        assert aim['visible']
        compare(r['beacon'][:2],[540+.8*(aim['pixel'][0]-540),380+.8*(aim['pixel'][1]-540)])
    points=list(zip(*[iter(r['marks'])]*3,strict=True))
    assert len(points)==(12 if row['duplicate'] else 6)
    for n,(x,y,radius) in enumerate(points):
        assert radius>=8 and 28+radius<x<1052-radius and 675+radius<y<922-radius
        for u,v,other in points[:n]:
            assert math.hypot(x-u,y-v)>radius+other+1


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    s=expected(row,report)
    compare(trace['state'],s)
    assert trace['frame']==i and trace['orientation'] in (-1,1)
    assert trace['crates']==int(not row['plan'] and not row['whole'] and s['sourceEye'][2]<0)
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=v<=p for c,v,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*(780-68)
    flags=[]
    for tag in range(1,48):
        if not pixels[tag]:
            continue
        l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
        lo,hi=(156,603) if tag<20 else (675,921)
        if not (clear[tag]==pixels[tag] and 28<=l<=h<1052 and lo<=t<=b<=hi
                and pixels[tag]<=(h-l+1)*(b-t+1)):
            flags.append([i,'Surface outside view',tag,l,h,t,b])

    def need(tag,minimum,show=True):
        if (clear[tag]<minimum if show else pixels[tag]>0):
            flags.append([i,'Coverage',tag,clear[tag],minimum if show else 0])
    need(11,0,False)
    for tag,n in ((20,80000),(21,200),(22,200),(23,280),(24,280)):
        need(tag,n)
    for j,length in enumerate(s['lengths']):
        need(25+j,110,row['duplicate'] or length>0)
    target=13 if row['plan'] else 9 if row['rider'] else 8
    if trace['target']!=target:
        flags.append([i,'Beacon or arrow centre',target,trace['target']])
    need(target,120)
    if row['plan']:
        need(12,60000)
        if row['wrong'] and trace['top'][13]>310 or not row['wrong'] and trace['right'][13]<610:
            flags.append([i,'Wrong direction arrow'])
    else:
        need(5,3500)
        need(6,2400)
        if trace['crates'] and not row['rider']:
            for tag,n in ((1,12000),(2,1500),(3,450),(4,3000)):
                need(tag,n)
        if row['view']==5:
            need(10,430,row['whole'])
        if row['caliper']:
            need(14,300)
            need(15,500,row['width']!=200)
        # A near-centre probe alone could miss a frozen-camera error.
        if not row['rider'] and not row['caliper']:
            l,h=trace['left'][8],trace['right'][8]
            if abs((l+h+1)/2-s['beacon'][0])>2.5:
                flags.append([i,'Red light parallax',l,h,s['beacon'][0]])
    count=len(s['marks'])//3
    assert len(trace['markTags'])==len(trace['markRgb'])==count
    for n in range(12):
        tag=27+n
        if n>=count:
            need(tag,0,False)
            continue
        x,y,radius=s['marks'][3*n:3*n+3]
        colour=score.GOLD if n%6<3 else score.MINT
        if trace['markTags'][n]!=tag or trace['markRgb'][n]!=colour:
            flags.append([i,'Lamp identity',n,trace['markTags'][n],trace['markRgb'][n]])
        dx=trace['left'][tag]+trace['right'][tag]+1-2*x
        dy=trace['top'][tag]+trace['bottom'][tag]+1-2*y
        if max(abs(dx),abs(dy))>2.1 or abs(clear[tag]-math.pi*radius*radius)>3*radius:
            flags.append([i,'Lamp extent',n,x,y,radius,clear[tag]])
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],
                owner=s['owner'],centre=s['centre'],lengths=s['lengths'],counts=s['counts'],
                lampCount=count,stopped=s['stopped'],velocity=s['velocity'],target=target,
                upperBeacon=None if row['plan'] else s['beacon'],clearance=s['clearance']),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def at(i,t=60):
        return trace[ids[i,t]]['state']
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    assert [at(i)['lengths'] for i in (22,23,26,33,34)]==score.MODEL['splitCm']
    assert at(26)['counts']==[3,3] and [at(i)['owner'] for i in (28,29)]==['A','B']
    assert at(29)['handoff'] and at(31)['handoff']
    compare(at(29)['velocity'],score.MODEL['afterVelocity'])
    compare(at(28)['velocity'],score.MODEL['beforeVelocity'])
    for i in (30,31,32,54,55,56):
        compare(at(i)['beacon'][:2],[540.,380.])
    compare([at(i)['beacon'][0] for i in (11,13,14)],[540.,540.,620.])
    compare(at(12,0)['beacon'][:2],[460.,380.])
    assert [at(i)['stopped'] for i in (44,47,50)]==[True,True,False]
    assert [at(i)['clearance'] for i in (44,47,50)]==[-70,-20,30]
    assert [at(i)['centre'] for i in (44,47,50)]==[-60,-60,85]
    compare(at(53)['position'],score.MODEL['finalPosition'])
    for a,b in ((15,16),(18,19),(22,23),(28,29),(33,34),(38,39),(44,47),(47,50)):
        if image(a)==image(b):
            flags.append([a,b,'Missing visual change'])
    for a,b in ((19,20),(29,31),(36,38),(39,41)):
        if image(a)!=image(b):
            flags.append([a,b,'Changed repeated experiment'])
    return dict(split=score.MODEL['splitCm'],handoff=48,trackedLamps=6,
                widthClearanceCm=[-70,-20,30],riseMetres=1.2,wrongDirectionIsPrediction=True,
                gameImplementationMeasured=False)
