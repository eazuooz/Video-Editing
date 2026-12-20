"""Verify independent motion, projected cargo, cable, release arrows and plane crossings."""
import math
import rope156 as model

import score156 as score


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


def marker(row,j,r,pin=False):
    if pin:
        return score.project(row,j,r['pinX'],model.H,-.32)
    return score.project(row,j,r['x'],r['y'],-.31)


def direction(row,j,r):
    for a,b in ((.64,.045),(.64,-.045),(1.23,.18),(1.23,-.18),(1.56,0)):
        yield score.project(row,j,r['x']+a*r['dx']-b*r['dy'],
                            r['y']+a*r['dy']+b*r['dx'],-.31)


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    for j,r in enumerate(expected(row,score.MODEL)):
        base=score.BASE[j]
        def safe(point,horizontal=0,vertical=0):
            x,y=point
            assert 282+horizontal<x<1039-horizontal and abs(y-base)+vertical<182,(row,j,x,y)
        safe(marker(row,j,r),29,27)
        safe(marker(row,j,r,True),26,24)
        if r['goal']:
            for x in (4.82,5.18):
                safe(score.project(row,j,x,1.22,.31))
        if r['attached']:
            assert r['tension']>0 and r['y']>0
            dx,dy=r['x']-r['pinX'],r['y']-model.H
            compare(math.hypot(dx,dy),r['length'])
            compare((dx*(r['vx']-r['pinV'])+dy*r['vy'])/r['length'],r['lengthRate'])
        elif r['crossed']:
            assert r['y']==0. and r['vy']<0 and not r['arrow']
            compare(r['x'],model.crossing(r['name'])['x'])
        else:
            assert r['y']>0 and r['tension']==0.
        if r['arrow']:
            compare(math.hypot(r['dx'],r['dy']),1.)
            compare(r['dx']*r['vy']-r['dy']*r['vx'],0.)
            assert r['dx']*r['vx']+r['dy']*r['vy']>0
            for point in direction(row,j,r):
                safe(point)
        if r['justReleased']:
            before=model.release(r['name'])
            for key in ('x','y','vx','vy'):
                compare(r[key],before[key])


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==2
    compare([trace[k] for k in ('cx','scale','seconds')],
            [score.camera(row['id']),float(score.SCALE),row['clock']/model.HZ])
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert all(len(trace[k])==2 for k in ('centerTags','pinTags','centerRgb'))
    flags=[]
    panels=[]
    for j,r in enumerate(trace['state']):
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
                l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
                if not (282<l<=h<1039 and base-185<=t<=b<=base+185 and pixels[tag]<=(h-l+1)*(b-t+1)):
                    flags.append([i,j,'Outside panel',part,l,h,t,b])
        def box(part,x0,x1,y0,y1,tol=2):
            tag=start+part
            for a,b,lo,hi in (('left','right',x0,x1),('top','bottom',y0,y1)):
                if abs(trace[a][tag]-lo)>tol or abs(trace[b][tag]+1-hi)>tol:
                    flags.append([i,j,'Projection',part,a,round(lo,2),round(hi,2),trace[a][tag],trace[b][tag]])
        u,v=marker(row,j,r)
        x,y=marker(row,j,r,True)
        need(0,640)
        need(1,710)
        need(2,60)
        box(2,u-5.25,u+5.25,v-5.2,v+5.2)
        box(1,u-27.3,u+27.3,v-3.06-27.66,v-3.06+27.66)
        need(3,320,r['attached'])
        need(4,920)
        need(5,65)
        box(5,x-5.46,x+5.46,y-5.4,y+5.4)
        if trace['centerTags'][j]!=start+2 or trace['pinTags'][j]!=start+5:
            flags.append([i,j,'Missing centre or pin'])
        inside=abs(r['x']-model.TARGET)<=model.TOL
        rgb=(0x52efad if inside else 0xff7d66) if r['crossed'] and r['goal'] else 0xfff8e4
        if trace['centerRgb'][j]!=rgb:
            flags.append([i,j,'Wrong centre light',trace['centerRgb'][j],rgb])
        need(6,380,r['arrow'])
        if r['arrow']:
            xs,ys=zip(*direction(row,j,r))
            box(6,min(xs),max(xs),min(ys),max(ys),2.5)
        need(7,28 if row['clock']>=36 else 0)
        need(8,1660)
        need(9,280,r['goal'])
        if r['goal']:
            a=score.project(row,j,4.827,0,.32)[0]
            b=score.project(row,j,5.173,0,.32)[0]
            tag=start+9
            if abs(trace['left'][tag]-a)>2 or abs(trace['right'][tag]+1-b)>2:
                flags.append([i,j,'Target guide width'])
        cue=row['id']
        count=(1 if j==0 else 4 if cue>=38 else 0) if 37<=cue<=39 else 0
        for n in range(4):
            need(10+n,115,n<count)
            if n<count:
                target=model.options()[n]['x']
                x,y=score.project(row,j,target,1.65,-.47)
                chosen=j==1 and cue==39 and abs(target-model.crossing('auto')['x'])<1e-6
                radius=score.SCALE*(.202 if chosen else .144)
                box(10+n,x-radius,x+radius,y-radius*.99,y+radius*.99)
        need(14,92,33<=cue<=36)
        for part in range(15,23):
            need(part,0,False)
        panels.append(dict(panel=j,name=r['name'],centre=[u,v],pin=[x,y],
                           position=[r['x'],r['y']],velocity=[r['vx'],r['vy']],
                           attached=r['attached'],crossed=r['crossed'],pixels=clear[start:start+15]))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def states(i,t=60):
        return trace[ids[i,t]]['state']
    def pair(i,key):
        return [p[key] for p in states(i)]
    for a,b in ((6,7),(7,8),(11,12),(12,13),(14,15),(15,17),(18,19),(19,20),(24,25),
                (25,26),(29,30),(31,32),(32,33),(33,34),(35,36),(36,37),(37,38),(38,39),(39,40),(40,41),(43,44),(46,47),
                (48,49),(49,50),(54,55),(55,56)):
        if hashes[f'{ids[a,60]:05}.png']==hashes[f'{ids[b,60]:05}.png']:
            flags.append([a,b,'Missing change'])
    compare(pair(6,'x'),[-2.4,-2.4])
    assert pair(8,'vx')[0]>0>pair(8,'vx')[1]
    assert pair(12,'justReleased')==[True,False] and pair(12,'vy')[0]<0
    assert pair(15,'justReleased')==[False,True] and pair(15,'vy')[1]>0
    assert pair(19,'vx')[1]>0>pair(20,'vx')[1]
    compare(pair(23,'length'),[3.,2.])
    assert pair(25,'x')[0]<0<pair(25,'x')[1]
    compare(pair(40,'length'),[3.,2.5])
    launch=next(r['state'] for r in trace if r['pose']['id']==40 and r['pose']['clock']==66)
    compare([r['justReleased'] for r in launch],[True,True])
    compare(pair(41,'x'),[3.806635,5.068486])
    assert [abs(x-model.TARGET)<=model.TOL for x in pair(41,'x')]==[False,True]
    compare(pair(47,'length'),[2.25,3.])
    compare(pair(47,'pinX'),[0.,.75])
    compare(pair(49,'lengthRate'),[0.,-1.40625])
    assert pair(49,'vy')[0]<pair(49,'vy')[1]<0
    compare(states(55),states(12))
    events={}
    for name in model.CASES:
        rows={r['pose']['clock']:s for r in trace for s in r['state'] if s['name']==name}
        indices=sorted(rows)
        events[name]=[indices[0],indices[-1]]
        for key,field in ((model.release(name)['tick'],'justReleased'),
                          (model.crossing(name)['firstTick'],'justCrossed')):
            if indices[0]<=key<=indices[-1]:
                assert rows[key][field]
                if key>indices[0]:
                    assert not rows[key-1][field]
    return dict(coveredTicks=events,crossX=pair(41,'x'),windAndRail=pair(47,'length'),
                releaseVerticalSpeed=pair(49,'vy'))
