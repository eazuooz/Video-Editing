"""Check projected section, visible knots, overlap shading and solver readouts."""
import math
import line160 as model

import score160 as score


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
        raise ValueError('Different tether model')
    return [score.state(row,j) for j in range(2)]


def dot_rgb(row,n,count):
    if row['view']==2 and n>=row['lit']:
        return 0x677079
    if not n and (count==13 or 8<=row['view']<=11):
        return 0xffcf56
    return 0x8affba if count==13 and n==12 else 0xfffae9


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    v=row['view']
    cx,cy,s=score.camera(v)
    for j,r in enumerate(expected(row,score.MODEL)):
        n=len(r['x'])
        assert n==len(r['y'])==(2 if v in (5,8,9,10,11,15,16) else 13)
        if n==13:
            compare([r['x'][0],r['y'][0]],list(model.PIN))
        if r['name'] in ('gravity','length','contact','knots'):
            assert row['clock']<=24
        def protect(x,y,radius):
            px,py=score.project(row,j,x,y)
            assert 282+radius<px<1039-radius and abs(py-score.BASE[j])+radius<183,(row,px,py,radius)
        for a,b in zip(r['x'],r['y']):
            protect(a,b,max(8,s*model.RADIUS))
        if n==13:
            protect(*model.RAIL,s*model.BAR)
            protect(3.27,2.40,.24*s)
            protect(*model.PIN,s*.097)
            if row['id']>=55:
                u=0 if row['id']==55 else -1
                protect(r['x'][u],r['y'][u],s*.133)
        if v in (15,16):
            assert row['clock']==24
            full=model.frame(r['name'],row['clock'])
            compare([list(p) for p in zip(r['x'],r['y'])],full['points'][6:8])
            protect(r['nearX'],r['nearY'],s*.070)
            compare(math.hypot(r['nearX']-model.RAIL[0],r['nearY']-model.RAIL[1]),
                    model.CLEAR-r['penetration'])
        if v in (8,9,10,11):
            protect(r['x'][0],r['y'][0],s*.059)
        if r['focus']>=0:
            for u in (r['focus'],r['focus']+1):
                protect(r['x'][u],r['y'][u],s*.094)


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==2
    compare([trace[k] for k in ('cx','cy','scale','seconds')],
            [*score.camera(row['view']),row['clock']/model.HZ])
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert len(trace['dotTags'])==len(trace['dotRgb'])==26
    v=row['view']
    s=score.camera(v)[2]
    flags=[]
    panels=[]
    for j,r in enumerate(trace['state']):
        start=2+23*j
        base=score.BASE[j]
        n=len(r['x'])
        def need(part,minimum,show=True,section=False):
            tag=start+part
            if not show:
                if pixels[tag]:
                    flags.append([i,j,'Unexpected surface',part,pixels[tag]])
                return
            if clear[tag]<minimum or clear[tag]!=pixels[tag]:
                flags.append([i,j,'Occlusion or area',part,minimum,clear[tag],pixels[tag]])
            if pixels[tag]:
                l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
                # The enlarged round rail continues below the inset by design.
                if not (282<l<=h<1039 and base-185<=t<=b<=base+(187 if section else 185)
                        and pixels[tag]<=(h-l+1)*(b-t+1)):
                    flags.append([i,j,'Outside panel',part,l,h,t,b])
        def box(part,x,y,radius):
            tag=start+part
            for a,b,mid in (('left','right',x),('top','bottom',y)):
                if abs(trace[a][tag]-(mid-radius))>2 or abs(trace[b][tag]+1-mid-radius)>2:
                    flags.append([i,j,'Marker bounds',part,a,mid,trace[a][tag],trace[b][tag]])
        need(0,1600 if n==13 else 3000)
        centers=[]
        for k in range(13):
            index=13*j+k
            if k>=n:
                need(1+k,0,False)
                assert trace['dotTags'][index]==trace['dotRgb'][index]==0
                continue
            x,y=score.project(row,j,r['x'][k],r['y'][k])
            radius=.014*s if n==2 else 4.9
            need(1+k,int(.86*math.pi*radius*radius))
            box(1+k,x,y,radius)
            centers.append([x,y])
            if trace['dotTags'][index]!=start+1+k or trace['dotRgb'][index]!=dot_rgb(row,k,n):
                flags.append([i,j,'Missing or miscoloured knot',k])
        need(14,3000 if n==13 else 24000,v!=5,n==2)
        need(15,640,n==13)
        need(16,90,n==13 or 8<=v<=11)
        need(17,80,(v==3 and row['lit']>0) or v==5 or r['focus']>=0)
        near=47<=row['id']<=50
        need(18,830,near)
        if near:
            x,y=score.project(row,j,r['nearX'],r['nearY'])
            if not (trace['left'][start+18]<x<trace['right'][start+18] and
                    trace['top'][start+18]<y<trace['bottom'][start+18]):
                flags.append([i,j,'Nearest point not marked'])
        need(19,140,row['id']>=55)
        need(20,0)
        red=pixels[start+20]
        if r['penetration']<1e-6 and red>4:
            flags.append([i,j,'False overlap',red])
        if r['penetration']*s>=4 and red<(35 if n==13 else 45):
            flags.append([i,j,'Overlap not visible',red])
        need(21,100*n if n==2 else 40*n)
        need(22,0,False)
        panels.append(dict(panel=j,name=r['name'],centers=centers,red=red,length=r['length'],
                           maxError=r['maxError'],penetration=r['penetration'],
                           pixels=clear[start:start+23]))
    return dict(frame=i,id=row['id'],view=v,tick=row['tick'],clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def states(i,t=60):
        return trace[ids[i,t]]['state']
    def pair(i,key):
        return [p[key] for p in states(i)]
    for a,b in ((3,4),(4,5),(7,8),(9,10),(11,12),(12,13),(15,16),(16,17),
                (18,19),(21,22),(22,23),(27,28),(29,30),(32,33),(33,34),
                (35,36),(36,37),(37,38),(38,39),(42,43),(44,45),(46,47),(51,52),
                (52,53),(53,54),(54,55),(55,56)):
        if hashes[f'{ids[a,60]:05}.png']==hashes[f'{ids[b,60]:05}.png']:
            flags.append([a,b,'Missing change'])
    compare(pair(14,'length'),[3.497876,3.006503])
    compare(pair(15,'length'),[.40,.10])
    compare(pair(16,'length'),[.25,.10])
    compare(pair(17,'length'),[.25,.25])
    compare(pair(23,'length'),[3.006503,3.872886])
    compare(pair(29,'length'),[.25,.192094])
    compare(pair(32,'penetration'),[0.,.0325945])
    compare(pair(35,'penetration'),[.0325945,.00527414])
    compare(pair(41,'maxError'),[.05188575,.00165851])
    compare(pair(44,'knotPenetration'),[0.,0.])
    compare(pair(47,'penetration'),[.025555,0.])
    for j in range(2):
        for axis in ('x','y'):
            compare(states(44)[j][axis][6:8],states(47)[j][axis])
    compare(states(50),states(47))
    motions={t['pose']['clock']:t['state'] for t in trace if t['pose']['view']>=17}
    assert set(motions)==set(range(181))
    compare([motions[180][1][axis][-1] for axis in ('x','y')],score.MODEL['endFreeXY'])
    return dict(coveredMotion=[0,180],initialContact=score.MODEL['firstNearTick'],
                separation=pair(29,'length'),cornerDepth=pair(35,'penetration'),
                peakSpanErrorAtOneSecond=pair(41,'maxError'),seventhSpanDepth=pair(47,'penetration'))
