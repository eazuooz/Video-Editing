"""Independent wire, marker, coverage-palette, history and pose checks."""
import math
import wire168 as model

import score168 as score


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
        assert type(actual) in (float,int) and math.isclose(actual,want,abs_tol=0.00001),(field,actual,want)
    else:
        assert type(want)==type(actual) and want==actual,(field,actual,want)


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Different wire model')
    return [score.state(row,j) for j in range(2)]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    for j,r in enumerate(expected(row,score.MODEL)):
        def fit(x,y,d=0):
            assert 282+d<x<1039-d and abs(y-score.BASE[j])+d<183,(row,j,x,y)
        pts=list(score.sample_points(row,j))
        assert len(pts)==4*r['taps']
        for x,y,hit in pts:
            fit(x,y,10)
            assert hit in (0,1)
        for u in (0,1):
            x,y=score.cable(r,j,u)
            h=.5*r['width']*(score.MACRO if r['zoom'] else score.CELL)
            fit(x,y-h)
            fit(x,y+h)
        assert len(r['values'])==120
        for n,val in enumerate(r['values']):
            fit(*score.cell_center(j,n),13)
            if val==-1:
                assert r['name']=='sparse' and (n%12)%2!=row['clock']%2
            else:
                assert 0<=val<=1
        if r['name']=='exact':
            for x in range(12):
                compare(float(sum(r['values'][x::12])),r['width'])
        if row['view']==17:
            now=model.frame(row['scene'],row['clock'])['one']
            assert r['mistakes']==sum(a!=now[n//12][n%12] for n,a in enumerate(r['values']))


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
    assert len(trace['cellTags'])==len(trace['cellRgb'])==240
    assert len(trace['sampleTags'])==len(trace['sampleRgb'])==32
    flags=[]
    panels=[]
    for j,r in enumerate(trace['state']):
        start=2+23*j
        base=score.BASE[j]
        v=row['view']
        def need(part,minimum,show=True):
            tag=start+part
            if not show:
                if pixels[tag]:
                    flags.append([i,j,'Unexpected surface',part,pixels[tag]])
                return
            if clear[tag]<minimum or clear[tag]!=pixels[tag]:
                flags.append([i,j,'Occlusion or area',part,minimum,clear[tag],pixels[tag]])
            if pixels[tag]:
                l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
                if not (282<l<=h<1039 and base-185<=t<=b<=base+185
                        and pixels[tag]<=(h-l+1)*(b-t+1)):
                    flags.append([i,j,'Outside panel',part,l,h,t,b])
        need(0,31000)
        x,y=score.cable(r,j,0)
        u,w=score.cable(r,j,1)
        h=(score.MACRO if r['zoom'] else score.CELL)*r['width']
        need(1,int(.62*(u-x)*h))
        tag=start+1
        if (abs(trace['left'][tag]-x)>2 or abs(trace['right'][tag]+1-u)>2 or
                abs(trace['top'][tag]-y+h/2)>2 or abs(trace['bottom'][tag]+1-w-h/2)>2):
            flags.append([i,j,'Projected strip',x,y,u,w,h])
        need(2,3100)
        need(3,1800,r['zoom'])
        pts=list(score.sample_points(row,j))
        for k in range(16):
            index=16*j+k
            marker=trace['sampleTags'][index]
            rgb=trace['sampleRgb'][index]
            if k>=len(pts):
                assert marker==rgb==0
                continue
            px,py,hit=pts[k]
            if marker!=start+(4 if hit else 5) or rgb!=(0x52ffaf if hit else 0xff5f46):
                flags.append([i,j,'Missing sample or wrong colour',k,px,py])
        hits=sum(h for x,y,h in pts)
        need(4,hits*142,hits>0)
        need(5,(len(pts)-hits)*142,len(pts)>hits)
        need(6,74000)
        need(7,8200)
        need(8,270)
        need(9,390 if r['zoom'] else 670)
        need(10,1200)
        need(11,620,r['zoom'] or v in (6,8,14,15))
        need(12,1290,v in (12,16))
        errors=r['mistakes'] if v==17 else 0
        need(13,errors*47,errors>0)
        for part in range(14,23):
            need(part,0,False)
        for n,val in enumerate(score.state(row,j)['values']):
            index=120*j+n
            actual=trace['cellRgb'][index]
            ink=score.ink(val)
            if trace['cellTags'][index]!=start+6 or any(
                    abs(((ink>>s)&255)-((actual>>s)&255))>1 for s in (16,8,0)):
                flags.append([i,j,'Grid centre',n,actual,ink])
        panels.append(dict(panel=j,method=r['name'],line=[x,y,u,w],thickness=h,sampleHits=hits,
                           missed=r['missed'],mistakes=r['mistakes'],pixels=clear[start:start+14]))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def states(i):
        return trace[ids[i,60]]['state']
    def pair(i,n):
        return [float(r['values'][n]) for r in states(i)]
    for a,b in ((3,4),(4,5),(5,6),(11,12),(12,13),(14,15),(15,16),(16,17),
                (18,19),(19,20),(20,21),(21,22),(22,23),(23,24),(24,25),(25,26),
                (26,27),(27,28),(29,30),(32,33),(33,34),(35,36),(36,37),(37,38),
                (38,39),(39,40),(40,41),(41,42),(44,45),(45,46),(46,47),(47,48),
                (48,49),(49,50),(50,51),(51,52),(53,54),(54,55),(55,56)):
        if hashes[f'{ids[a,60]:05}.png']==hashes[f'{ids[b,60]:05}.png']:
            flags.append([a,b,'Missing change'])
    compare(pair(11,29),[1.,.5])
    compare(pair(14,29),[0.,.25])
    compare(pair(14,41),[0.,.25])
    compare(pair(27,29),[1.,.75])
    compare(pair(29,29),[0.,0.])
    compare(pair(32,29),[1.,.5])
    compare(pair(33,29),[0.,.5])
    compare(pair(35,29),[0.,.25])
    compare(pair(44,48),[0.,.72624274])
    compare(pair(46,48),[.72624274,0.])
    compare(pair(47,48),[.0969417,0.])
    misses=[q['mistakes'] for q in states(51)]
    cut=[q['mistakes'] for q in states(53)]
    assert misses==[6,0] and cut==[6,18]
    sweep={r['pose']['clock']:r['state'] for r in trace if r['pose']['view']==12}
    assert set(sweep)==set(range(33))
    blank=[sum(not any(s[j]['values']) for s in sweep.values()) for j in (0,1)]
    assert blank==[s['missed'] for s in states(38)]==[16,0]
    return dict(blank=blank,checked=len(sweep),beforeCut=misses,afterCut=cut,
                remainingAtOldRow=pair(46,48),finalOldRow=pair(47,48))
