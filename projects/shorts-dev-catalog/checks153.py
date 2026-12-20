"""Verify both test views, the section, a one-centimetre gap and the first hit."""
import math
import cover153 as model

import score153 as score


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
        raise ValueError('Different paint model')
    return [score.state(row,j) for j in range(2)]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    data=expected(row,score.MODEL)
    for j,r in enumerate(data):
        c=r['camera']
        u,v=score.centre(row,j)
        radius=score.scale(c)*model.RADIUS
        assert 287<u-radius<u+radius<1037 and abs(v-score.BASE[j])+radius<182
        if c==score.SECTION:
            assert u-radius>=310
            assert row['clock']>=18 and r['active']
            # Crop stops within the body. It never crops the first surface.
            for x,z in ((.13,-.4),(.47,.12),(.33,-.5),(.33,-.24)):
                a,b=score.project(c,j,x,1.1,z)
                assert 282<a<1030 and abs(b-score.BASE[j])<=165
            assert radius*2*375/1080>33
        else:
            # Barrel, robot, lead surface and the whole sign must fit.
            for x,y,z in ((-1.54,.03,-2.16),(.5,2.05,.718),(-.5,.5,0),(.33,1.43,-.34)):
                a,b=score.project(c,j,x,y,z)
                assert 282<a<1030 and abs(b-score.BASE[j])<=180
            assert radius*2*375/1080>5.8
        if r['target']:
            assert r['first']==math.ceil(r['at'])<=row['clock']
            compare(math.hypot(r['x']-r['px'],r['z']-r['pz']),model.RADIUS)
            assert not (r['target']==2 and not r['active'])
        else:
            assert r['first']==-1 and r['at']==-1
        if r['blocked']:
            assert not r['active'] and c!=score.SECTION
    if row['id']<=20:
        for k in ('target','x','z','at','first','px','pz','justHit','active'):
            assert data[0][k]==data[1][k]


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['drums']==2
    cut=trace['state'][1]['camera']==score.SECTION
    compare([trace[k] for k in ('cx','scale','seconds')],
            [.3 if cut else 0.,960. if cut else 168.,row['clock']/60])
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert len(trace['centerTags'])==2 and len(trace['gapTags'])==7
    flags=[]
    panels=[]
    emphasis=score.emphasis(row['id'])
    for j,r in enumerate(trace['state']):
        start=2+j*23
        base=score.BASE[j]
        c=r['camera']
        rear,side=c==score.REAR,c==score.SIDE
        u,v=score.centre(row,j)
        def need(part,minimum,show=True):
            tag=start+part
            if not show:
                if pixels[tag]:
                    flags.append([i,j,'Unexpected geometry',part,pixels[tag]])
                return
            if clear[tag]<minimum or clear[tag]!=pixels[tag]:
                flags.append([i,j,'Missing, cropped or covered',part,minimum,clear[tag],pixels[tag]])
            if pixels[tag]:
                l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
                if not (282<l<=h<1038 and base-185<=t<=b<=base+185 and pixels[tag]<=(h-l+1)*(b-t+1)):
                    flags.append([i,j,'Outside panel',part,l,h,t,b])
        def bounds(part,x0,x1,y0,y1,tol=2):
            tag=start+part
            for a,b,lo,hi in (('left','right',x0,x1),('top','bottom',y0,y1)):
                if abs(trace[a][tag]-lo)>tol or abs(trace[b][tag]+1-hi)>tol:
                    flags.append([i,j,'Projection',part,a,round(lo,3),round(hi,3),trace[a][tag],trace[b][tag]])
        need(0,11000)
        need(1,2400,not cut)
        need(2,2600,not cut)
        need(3,720,side)
        need(4,1050,not cut)
        need(5,520 if rear else 38 if side else 305)
        need(6,560 if side else 7000,not r['active'])
        need(7,6400 if cut else 560 if side else 7000,r['active'])
        if cut:
            bounds(7,score.MID-.145*960,score.MID-.085*960,base-.17*960,base)
            bounds(0,score.MID+.255*960,score.MID+.375*960,base-.17*960,base+.17*960)
        elif rear:
            bounds(5,score.MID-.33*168,score.MID+.33*168,base-.35*168,base+.31*168)
        else:
            bounds(5,score.MID+.08*168,score.MID+.14*168,base-.35*168,base+.31*168)
        # At tick 22 in the rear view a centre ray to the exact box is tangent.
        # The painted emblem projects up to 5 mm in front of that geometric face.
        emblem=rear and row['clock']==22
        hidden=rear and (r['blocked'] or emblem)
        visible=r['ready'] and not hidden
        need(8,5200 if cut else 42 if r['blocked'] else 126,visible)
        if visible and not r['blocked']:
            radius=score.scale(c)*model.RADIUS
            bounds(8,u-radius,u+radius,v-radius,v+radius,3.3)
        centre=trace['centerTags'][j]
        if r['ready']:
            wanted=start+(6 if r['blocked'] or emblem else 13 if emphasis['centres'] else 8)
            if centre!=wanted:
                flags.append([i,j,'Centre line',centre,wanted])
        need(9,105 if side else 290,not rear and r['target']!=0)
        need(10,20,side and r['ready'])
        need(11,315,emphasis['meter'])
        need(12,0,False)
        need(13,130,emphasis['centres'])
        need(14,115,emphasis['radius'])
        need(15,240,emphasis['gap'] and j==1)
        need(16,58,not r['ready'])
        for part in range(17,23):
            need(part,0,False)
        panels.append(dict(panel=j,camera=c,active=r['active'],center=[u,v],target=r['target'],
                           point=[r['px'],r['pz']] if r['target'] else None,
                           centerTag=centre,rayBlocked=r['blocked'],emblemAtTangency=emblem,
                           pixels=clear[start:start+17]))
    if trace['gapTags']!=[int(emphasis['gap'])]*7:
        flags.append([i,'1 cm gap not clear',trace['gapTags']])
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({x['orientation'] for x in trace})==1
    def end(i):
        return trace[ids[i,60]]['state']
    for a,b,start,stop in score.TRIALS:
        changes={}
        for key,k in ids.items():
            if a<=key[0]<=b:
                changes.setdefault(trace[k]['pose']['clock'],hashes[f'{k:05}.png'])
        assert sorted(changes)==list(range(start,stop+1))
        if len(set(changes.values()))!=len(changes):
            flags.append([a,b,'Repeated flight frame'])
    for a,b in ((5,6),(9,10),(10,11),(20,21),(22,23),(29,30),(32,33),(34,35),
                (38,39),(40,41),(44,45),(47,48),(53,54)):
        if hashes[f'{ids[a,60]:05}.png']==hashes[f'{ids[b,60]:05}.png']:
            flags.append([a,b,'Missing change'])
    assert [p['blocked'] for p in end(17)]==[True,False]
    compare([p['z'] for p in end(17)],[-.25,-.25])
    compare([p['z'] for p in end(25)],[-.45,-.45])
    assert [p['target'] for p in end(25)]==[0,2]
    for cue in (29,32,56):
        assert [p['target'] for p in end(cue)]==[1,2]
        compare([p['at'] for p in end(cue)],[28.,20.])
        compare(end(cue)[0]['z']-end(cue)[1]['z'],.4)
    assert [p['target'] for p in end(43)]==[2,0]
    compare([p['at'] for p in end(50)],[20.2,28.])
    compare([p['px'] for p in end(50)],[.30,.36])
    assert [p['target'] for p in end(50)]==[2,1]
    clearance=end(47)[1]['x']-model.RADIUS-model.SIGN[0][1]
    compare(clearance,.01)
    return dict(centresAt24=[p['z'] for p in end(17)],firstTicks=[p['first'] for p in end(29)],
                edgeTicks=[p['at'] for p in end(50)],gapMetres=round(clearance,6),
                gapPhonePixels=round(clearance*960*375/1080,3))
