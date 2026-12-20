"""Check both projected benches and every individual weld, support, heading and cargo."""
import math
from itertools import product

import score150 as score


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


def local(state,n,u,h,v):
    a=state['angle'][n]
    c,s=math.cos(a),math.sin(a)
    return (state['x'][n]+u*c-v*s,state['y'][n]+h,state['z'][n]+u*s+v*c)


def corners(state,n):
    return [local(state,n,*p) for p in product((-.36,.36),(-.15,.15),(-.27,.27))]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    for j,base in enumerate(score.BASE):
        def safe(x,y,z):
            u,v=score.project(row,j,x,y,z)
            assert 287<u<1035 and abs(v-base)<182,(row,j,u,v)
        p=score.state(row,j)
        for n in range(3):
            for corner in corners(p,n):
                safe(*corner)
            for corner in product((-.283,-.027),(.152,.336),(-.13,.13)):
                safe(*local(p,n,*corner))
            clearance=p['y'][n]-.15-p['height']
            assert clearance>=-1.e-6
            if p['mode']==score.DROP and row['clock']:
                assert clearance>.14
            if n:
                # Even the circumscribed discs cannot touch. Tips may touch only when
                # stationary and unjoined. Adjacent welded ends share their seam.
                gap=math.dist(local(p,n,0,0,0),local(p,n-1,0,0,0))
                assert gap-2*math.hypot(.36,.27)>.09999
                if p['links']&(1<<(n-1)):
                    assert abs(gap-1)<2.e-6 and p['angle'][n-1]==p['angle'][n]
        if p['tips']:
            assert not p['links'] and not row['clock'] and p['mode']==score.SLIDE
            assert 0<=.28*(1-p['tips'])<=.28
        if p['mode']==score.SLIDE:
            assert p['x']==[0,1,2] and p['y']==[2]*3
            assert not any(p['angle']) and (not row['clock'] or not p['tips'])
            assert .36<.397<.423<1-.36
            safe(-.89,1.843,p['z'][0])
        elif p['mode']==score.TURN:
            assert p['y']==[2]*3 and not p['held']
            compare(p['distance'],2.)
            safe(2.91,1.84,.56)
        else:
            assert p['x']==[0,1,2] and p['z']==[0]*3
            safe(2.89,.465,0)
            safe(-.75,.28,-.145)
            if p['links']&4:
                # A U-shaped brace joins the rear edge of both ends. The cross
                # member starts beyond z=.95. The middle ends at z=.27.
                assert p['locked']==7
                safe(2.21,2.04,1.09)
                rear_bottom=score.project(row,j,1,1.91,.95)[1]
                middle_roof=score.project(row,j,1,2.336,.13)[1]
                assert middle_roof-rear_bottom>5


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Model changed')
    return [score.state(row,j) for j in range(2)]


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==6
    scale,*_=score.camera(row['id'])
    compare([trace[k] for k in ('cx','scale','seconds')],[1.,float(scale),row['clock']/60])
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    flags=[]
    panels=[]
    for j,p in enumerate(trace['state']):
        start=2+j*23
        base=score.BASE[j]
        def need(part,minimum,show=True):
            tag=start+part
            if not show:
                if pixels[tag]:
                    flags.append([i,j,'Unexpected surface',part,pixels[tag]])
                return
            if clear[tag]<minimum or clear[tag]!=pixels[tag]:
                flags.append([i,j,'Occlusion or area',part,minimum,clear[tag],pixels[tag]])
            if pixels[tag]:
                l,r,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
                if not (282<l<=r<1038 and base-185<=t<=b<=base+185 and pixels[tag]<=(r-l+1)*(b-t+1)):
                    flags.append([i,j,'Panel extent',part,l,r,t,b])
        def bounds(part,points,tolerance=2,axes='x'):
            tag=start+part
            uv=[score.project(row,j,*pt) for pt in points]
            for ax,l,r,q in [('x','left','right',0),('y','top','bottom',1)]:
                if ax not in axes:
                    continue
                a=min(pt[q] for pt in uv)
                b=max(pt[q] for pt in uv)
                if abs(trace[l][tag]-a)>tolerance or abs(trace[r][tag]+1-b)>tolerance:
                    flags.append([i,j,'Projection',part,ax,round(a,2),round(b,2),trace[l][tag],trace[r][tag]])
        drop=p['mode']==score.DROP
        for n in range(3):
            need(n,3000)
            need(n+3,440)
            need(n+6,345 if drop else 510)
            bounds(n,corners(p,n),2.5,'x' if drop else 'xy')
            # Box_1 can be bevelled at the corners. The fully exposed triangle
            # acts as a more precise fiducial, including its turn in local space.
            bounds(n+3,[local(p,n,*r) for r in product((-.283,-.027),(.152,.336),(-.13,.13))],8,'xy')
            tri=[local(p,n,.151+du,.155,v) for du,v in ((0,.178),(-.125,-.137),(.125,-.137))]
            bounds(n+6,tri,2.6,'xy')
            need(n+15,340,drop)
        for n in range(2):
            attached=p['links']&(1<<n)
            need(9+n,660,attached)
            if attached and drop:
                bounds(9+n,[(n+.36,0,0),(n+.64,0,0)])
            need(18+n,max(1,round(750*p['tips'])),p['tips']>0)
        rear=p['links']&4
        need(11,310,rear)
        need(12,310,rear)
        need(13,3100,rear)
        if rear:
            bounds(13,[(.07,1.91,.95),(2.21,2.04,1.09)],2.1,'xy')
        need(14,2400,p['held'])
        need(20,190)
        need(21,220)
        if drop:
            bounds(21,[(2.55,p['y'][2]-.035,-.003),
                       (2.89,max(2,p['y'][2]+.035),-.003)],2,'xy')
        elif p['mode']==score.SLIDE:
            bounds(21,[(-.89,0,min(0,p['z'][0]-.035)),(-.55,0,p['z'][0]+.035)],2,'xy')
        need(22,225,drop and not p['links']&2)
        panels.append(dict(panel=j,locked=p['locked'],links=p['links'],visible=clear[start:start+23],
                           centreX=p['x'],centreY=p['y'],centreZ=p['z'],angle=p['angle'],
                           reading=score.reading(row,j),distance=p['distance']))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],
                clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({x['orientation'] for x in trace})==1
    def states(i,t=60):
        return trace[ids[i,t]]['state']
    for trial in score.TRIALS:
        clocks={r['pose']['clock'] for r in trace if r['pose']['id'] in dict(trial)}
        assert clocks==set(range(31))
        keys=[ids[k] for k in ids if k[0] in dict(trial)]
        first={}
        for idx in keys:
            t=trace[idx]['pose']['clock']
            first.setdefault(t,hashes[f'{idx:05}.png'])
        if len(set(first.values()))!=31:
            flags.append([trial[0][0],'Frozen or repeated motion'])
    for a,b in ((4,5),(7,8),(8,9),(29,30),(30,31),(36,37),(37,38),(39,40),(40,41),
                (47,48),(48,49),(50,51),(54,55),(55,56)):
        if hashes[f'{ids[a,60]:05}.png']==hashes[f'{ids[b,60]:05}.png']:
            flags.append([a,b,'Missing visual change'])
    compare([p['links'] for p in states(8)],[0,3])
    compare([p['tips'] for p in states(9)],[0.,0.])
    compare([p['angle'] for p in states(17)],[[math.pi/2,0.,0.],[math.pi/2]*3])
    compare([p['z'] for p in states(17)],[[0.]*3,[-1.,0.,1.]])
    for cue in (11,26):
        compare([p['z'] for p in states(cue)],[[1.5,0.,0.],[.5]*3])
    compare([p['y'] for p in states(34)],[[.77375]*3,[2.]*3])
    for cue in (43,53):
        compare([p['y'] for p in states(cue)],[[2.,2.,.77375],[2.]*3])
    compare([p['links'] for p in states(43)],[1,3])
    compare([p['links'] for p in states(50)],[3,7])
    compare([p['links'] for p in states(53)],[1,5])
    return dict(headingRadians=[p['angle'] for p in states(17)],slideMetres=[p['z'] for p in states(26)],
                drops={str(i):[p['y'] for p in states(i)] for i in (34,43,53)},
                finalLinks=[p['links'] for p in states(53)],ticksPerTrial=31)
