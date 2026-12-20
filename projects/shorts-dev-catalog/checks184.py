"""Validate the road camera, map distances, held time and building deadlines."""
import math
import re
import stream184 as model

import score184 as score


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
        raise ValueError('Different street bench')
    return [score.state(row,j) for j in range(2)]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    a,b=expected(row,score.MODEL)
    if row['view'] in (6,7):
        assert a['k']==2*b['k'] and a['z']==b['z']
    else:
        assert a['k']==b['k'] and a['lane']==b['lane'] and a['crossX']==b['crossX']
    for j,r in enumerate((a,b)):
        assert not model.movement(r['name'],r['k'])['collision']
        assert r['slots']==sum(1<=n<=4 for n in r['stages'])
        assert r['missing']==(r['needed']<=r['k']<r['ready'])
        assert not (r['active'][2] and r['missing'])
        assert len(r['ids'])==r['sight']//10
        for d in (0,r['sight'],r['ahead']):
            x,y=score.map_xy(r,j,3.,r['z']+d)
            assert 750<x<1036 and score.BASE[j]-154<y<score.BASE[j]+110
        if r['k']==150:
            x,y=score.front_xy(r,j,3.,.9,60.)
            assert x==504 and score.BASE[j]-22<=y<=score.BASE[j]-11
        if r['active'][2] and r['z']<=70:
            x,y=score.front_xy(r,j,8.6,2.4,80.)
            assert 515<x<680 and abs(y-score.BASE[j])<100


MINT=0x51ffc8
GOLD=0xffc340
INK=0x0d2239


def targets(r):
    cells=[(18,MINT) if n==4 else (19,GOLD) if 1<=n<=3 else (17,0x435873)
           for n in r['stages']]
    filled=(16,MINT if r['progress']==1 else GOLD)
    return [*cells,(11,MINT),(15,MINT),(14,GOLD) if r['ahead'] else cells[0],
            filled if r['progress']>0 else (17,INK),filled if r['progress']==1 else (17,INK),
            (9,MINT),(21,GOLD)]


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==16
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    assert len(trace['windshield'])==2 and all(re.fullmatch('[0-9a-f]{64}',h) for h in trace['windshield'])
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert len(trace['probeTags'])==len(trace['probeRgb'])==30
    flags=[]
    results=[]
    for j,r in enumerate(trace['state']):
        start=22*j
        base=score.BASE[j]
        for part in range(1,22):
            tag=start+part
            if not pixels[tag]:
                continue
            l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
            if not (clear[tag]==pixels[tag] and 274<l<=h<=1043 and
                    base-168<=t<=b<=base+168 and pixels[tag]<=(h-l+1)*(b-t+1)):
                flags.append([i,j,'Clipped or obscured',part,l,h,t,b])
            if part<10 and (l<276 or h>=732 or t<base-166 or b>=base+116):
                flags.append([i,j,'Outside windscreen',part])
        def need(part,minimum):
            if clear[start+part]<minimum:
                flags.append([i,j,'Missing surface',part,clear[start+part],minimum])
        for part,n in ((1,1000),(2,1500),(3,500),(4,40),(6,4),(9,6000),
                       (10,22000),(11,210),(13,480),(15,500),(17,3000),(21,120)):
            need(part,n)
        if sum(pixels[start+1:start+10])!=456*282:
            flags.append([i,j,'Windshield area'])
        if r['k']==150:
            need(5,65)
            need(12,180)
            l,h=trace['left'][start+5],trace['right'][start+5]
            if not l<504<h:
                flags.append([i,j,'Crossing not centered',l,h])
        if not r['active'][2] and pixels[start+8]:
            flags.append([i,j,'Premature building'])
        if r['active'][2] and r['z']<=70:
            need(8,700)
        for tag,dist in ((14,r['ahead']),(15,r['sight'])):
            n=start+tag
            if dist:
                y=base+94-3.6*dist
                if abs(trace['top'][n]-(y-3.5))>1 or abs(trace['bottom'][n]-(base+96))>1:
                    flags.append([i,j,'Map ruler',dist])
            elif pixels[n]:
                flags.append([i,j,'Unexpected request line'])
        bar=start+16
        width=trace['right'][bar]+1-trace['left'][bar] if pixels[bar] else 0
        if abs(width-420*r['progress'])>.8 or (width and trace['left'][bar]!=294):
            flags.append([i,j,'Wrong preparation length',width,r['progress']])
        for m,(tag,rgb) in enumerate(targets(r)):
            index=j*15+m
            if trace['probeTags'][index]!=start+tag or trace['probeRgb'][index]!=rgb:
                flags.append([i,j,'Dashboard probe',m,trace['probeTags'][index],trace['probeRgb'][index]])
        results.append(dict(name=r['name'],k=r['k'],z=r['z'],slots=r['slots'],passed=r['passed'],
                            traffic=r['ids'],entry=r['entry'],missing=r['missing'],workPixels=width,
                            visiblePixels=pixels[start+8],crossingPixels=pixels[start+5]))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],panels=results),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def at(i,t=60):
        return trace[ids[i,t]]
    def states(i,t=60):
        return at(i,t)['state']
    def pair(i,k,t=60):
        return [r[k] for r in states(i,t)]
    def image(i):
        return hashes[f'{ids[i,60]:05}.png']
    compare(pair(4,'crossX'),[3.,3.])
    assert pair(7,'passed')==[4,6] and pair(8,'passed')==[4,6]
    assert pair(11,'held')==[0,60]
    assert pair(14,'slots')==[8,3]
    assert pair(17,'request')==[0,90]
    assert pair(20,'k')==[300,150]
    compare(pair(23,'z'),[50.,50.])
    compare(pair(23,'progress'),[1.,.5])
    assert pair(25,'entry')==pair(25,'k')==[180,180]
    assert pair(26,'missing',58)==[False,True] and pair(26,'missing')==[False,False]
    assert pair(29,'needed')==[150,210]
    compare(pair(32,'progress'),[1.,.5])
    assert pair(35,'missing')==[True,False]
    assert pair(37,'needed')==[150,120]
    assert pair(41,'missing')==[True,False]
    assert pair(44,'slots')==[3,4]
    assert [p['stages'][0] for p in states(45)]==[4,5]
    for i in (4,7,23,25,32,35,41):
        if len(set(at(i)['windshield']))!=2:
            flags.append([i,'Missing driver contrast'])
    for i in (20,23,26,29,35,41):
        t=59 if i==35 else 58
        if at(i,t)['windshield'][1]==at(i)['windshield'][1]:
            flags.append([i,'No motion across deadline'])
    for i,j in ((7,8),(20,23),(11,56)):
        if image(i)!=image(j):
            flags.append([i,j,'Different rendering of matching setups'])
    return dict(crossingTick=150,passed=pair(7,'passed'),used=pair(44,'slots'),
                slowFastAtNeed=pair(23,'progress'),firstLate=150,entry=180,completion=210,
                independentTraffic=True,engineBenchmarked=False)
