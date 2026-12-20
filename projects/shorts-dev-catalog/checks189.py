"""Verify each physical step, model award, displayed award and visible gauges."""
import math
import re
import pulse189 as model

import score189 as score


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
        raise ValueError('Different recovery bench')
    return [score.state(row,j) for j in range(2)]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    a,b=expected(row,score.MODEL)
    v=row['view']
    for j,r in enumerate((a,b)):
        assert 0<=r['hp']<=5 and len(score.cells(r))==5
        assert r['rawHp']-r['rawGain']+r['gain']==r['hp']
        assert r['maxAward']==(1 if v in (10,11,12) or (v==9 and j) else 2)
        assert r['gain']==min(r['maxAward'],r['rawGain'])
        assert r['gap']>=0 and math.isclose(r['x']+r['gap'],3.)
        _,scale,_=score.camera(row)
        x,y=score.project(row,j,r['x'])
        tx,ty=score.project(row,j,3.5)
        assert 285<x-.25*scale and tx+.25*scale<1035
        assert score.BASE[j]-116<y-.25*scale and y+.25*scale<score.BASE[j]+145
        assert y==ty and math.isclose(tx-x-.5*scale,r['gap']*scale,abs_tol=.0001)
        if r['radius']:
            assert r['inside']==(r['gap']<=r['radius'])
    if v in (9,10,11):
        assert a['x']==b['x'] and a['gap']==b['gap']
    if v==9:
        assert a['rawHp']==b['rawHp'] and a['rawGain']==b['rawGain']


def targets(row,r):
    # Five health cells, the two physical centres, then timer or contact gap.
    cells=[(11 if color==score.LOSS else 12 if color==score.EMPTY else 10,color)
           for color in score.cells(r)]
    out=cells+[(7,score.EYE),(9,score.FILL if r['off'] else 0xff5144)]
    if r['rule'] in ('shelter','counter'):
        k=row['clock']
        out.append((21,0xffcc58 if k==0 else score.FILL if k<=60 else 0xff5144))
    elif row['view']==7:
        out.append((5 if r['gap']==0 else 1,None))
    else:
        out.append(cells[2])
    return out


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==2
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert len(trace['probeTags'])==len(trace['probeRgb'])==16
    flags=[]
    results=[]
    v=row['view']
    for j,r in enumerate(trace['state']):
        start=22*j
        base=score.BASE[j]
        for part in range(1,22):
            tag=start+part
            if not pixels[tag]:
                continue
            l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
            if not (clear[tag]==pixels[tag] and 280<=l<=h<1040 and
                    base-184<=t<=b<base+184 and pixels[tag]<=(h-l+1)*(b-t+1)):
                flags.append([i,j,'Clipped or obscured',part,l,h,t,b])
        def need(part,minimum):
            if clear[start+part]<minimum:
                flags.append([i,j,'Missing surface',part,clear[start+part],minimum])
        for part,n in ((1,15000),(2,3000),(4,350),(5,1300),(6,810),(7,152),
                       (8,1600),(9,230),(13,3600),(20,130)):
            need(part,n)
        if v!=7:
            need(3,2000)
        if r['rule'] in ('shelter','counter'):
            need(21,550)
            bar=start+14
            width=trace['right'][bar]+1-trace['left'][bar] if pixels[bar] else 0
            if width!=5*r['remaining'] or (width and trace['left'][bar]!=656):
                flags.append([i,j,'Timer length',width,r['remaining']])
        elif pixels[start+14] or pixels[start+21]:
            flags.append([i,j,'Unexpected timer'])
        for n,cells in ((10,r['hp']),(11,r['orange']),(12,5-r['hp']-r['orange'])):
            if pixels[start+n]!=49*39*cells:
                flags.append([i,j,'Wrong health cell area',n,cells,pixels[start+n]])
        if r['hit']:
            need(15,230)
        if 0<=r['beam']<8:
            need(16,260)
        if 0<=r['age']<12:
            need(17,280)
        if r['pressure']=='spark' and row['clock']==45:
            need(19,135)
        if r['pressure']=='shrink':
            need(18,900)
        for tag,x in ((7,r['x']),(9,3.5)):
            m=start+tag
            a,b=score.project(row,j,x)
            if abs(trace['left'][m]+trace['right'][m]+1-2*a)>2 or abs(
                    trace['top'][m]+trace['bottom'][m]+1-2*b)>2:
                flags.append([i,j,'Off-axis marker',tag,a,b])
        for m,(tag,rgb) in enumerate(targets(row,r)):
            n=j*8+m
            if trace['probeTags'][n]!=start+tag or (rgb is not None and trace['probeRgb'][n]!=rgb):
                flags.append([i,j,'Probe failed',m,trace['probeTags'][n],trace['probeRgb'][n]])
        results.append(dict(route=r['route'],rule=r['rule'],hp=r['hp'],rawHp=r['rawHp'],
                            limit=r['maxAward'],gain=r['gain'],cells=score.cells(r),gap=r['gap'],
                            remaining=r['remaining'],eligible=r['eligible'],inside=r['inside']))
    return dict(frame=i,id=row['id'],view=v,tick=row['tick'],clock=row['clock'],panels=results),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def at(i,t=60):
        return trace[ids[i,t]]
    def pair(i,k,t=60):
        return [r[k] for r in at(i,t)['state']]
    def hp(i):
        return pair(i,'hp')
    def image(i):
        return hashes[f'{ids[i,60]:05}.png']
    assert hp(3)==[5,5] and hp(4)==[3,3] and pair(4,'orange')==[2,2]
    assert hp(8)==[5,3] and hp(11)==[3,5] and hp(13)==[5,5]
    assert hp(17)==[3,5] and hp(19)==[3,5] and hp(22)==[3,5]
    compare(pair(22,'gap'),[.05,0.])
    assert pair(22,'off')==[True,True] and pair(22,'command')==[True,True]
    assert pair(29,'rawHp')==[5,5] and hp(29)==[5,4]
    assert pair(32,'remaining')==[1,1] and pair(32,'orange')==[2,2]
    assert pair(33,'eligible')==[True,True] and pair(34,'eligible')==[False,False]
    assert pair(33,'command')==[True,False] and pair(34,'command')==[False,True]
    assert pair(33,'off')==[True,False] and pair(34,'off')==[True,True]
    assert hp(33)==hp(34)==hp(35)==[4,3] and hp(37)==[4,4]
    assert hp(41)==[2,3] and hp(43)==[4,3] and hp(44)==[4,5]
    assert pair(47,'inside')==[True,True] and pair(48,'inside')==[False,True]
    assert hp(49)==[3,3] and hp(50)==[2,3]
    assert hp(52)==[5,5] and hp(56)==[4,5]
    for a,b in ((3,4),(13,17),(21,22),(32,33),(33,34),(40,41),(43,44),(47,48),(49,50)):
        if image(a)==image(b):
            flags.append([a,b,'Missing transition'])
    if image(41)!=hashes[f'{ids[42,0]:05}.png']:
        flags.append([41,42,'Spark handoff changed'])
    for a,b in ((43,54),(44,55)):
        if image(a)!=image(b):
            flags.append([a,b,'Changed repeated setup'])
    return dict(initial=hp(4),commandOnly=hp(13),gap=pair(22,'gap'),
                baseAward=pair(29,'rawGain'),cappedAward=pair(29,'gain'),
                deadline=hp(33),oneLate=hp(34),spark=hp(44),zone=hp(50),
                measuredPlayerChoice=False)
