"""Verify native geometry, per-ray intersections, floor samples and visible board cells."""
from math import isclose
import score173 as score


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert report['directions']==32 and report['radius']==.5 and report['unit']=='m'
    ref=score.expected(row)
    state=trace['state']
    assert state['overhead'] and ref['vertical'] is None
    for k in ('mask','full','inside'):
        assert state[k]==ref[k],(k,i)
    for k in ('boxes','camera','window','probe','metres','projected'):
        tol=.002 if k in ('camera','probe','projected') else .000003
        assert all(isclose(a,b,abs_tol=tol) for a,b in zip(state[k],ref[k],strict=True)),(k,i)
    px,safe,x0,y0,x1,y1=(trace[p] for p in ('pixels','safe','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,x0,y0,x1,y1))
    assert all(type(n)==int and n>=0 for n in px+safe)
    assert sum(px)==1080**2 and sum(safe)==1024*780
    flags=[]
    def require(ok,reason,*info):
        if not ok:
            flags.append([i,reason,*info])
    def box(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def centre(tag,x,y,tol=1.5):
        require(abs(x0[tag]+x1[tag]+1-2*x)<2*tol and abs(y0[tag]+y1[tag]+1-2*y)<2*tol,
                'Projection',tag,[x,y],box(tag))
    for tag in range(2,40):
        require(px[tag]==safe[tag],'Outside guide',tag,px[tag],safe[tag])
        if px[tag]:
            x,y,r,b=box(tag)
            require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                    'Safe bounds',tag,box(tag))
    v=row['view']
    require(px[1]>160000,'Missing floor',px[1])
    require(trace['chart']==ref['marks'],'Wrong board',len(trace['chart']))
    if v in score.METERS:
        wanted=sum(ref['marks'])
        margin=80 if row['dense'] else 800
        require(px[7]>=wanted*margin and px[6]>=(len(ref['marks'])-wanted)*margin,
                'Insufficient filled squares or open rings',px[7],px[6])
    if v in score.DETAIL:
        n=ref['full']
        require(trace['floorHits']==n,'Wrong floor hit count',trace['floorHits'],n)
        rgb=trace['floorRgb']
        channels=[(rgb>>k)&255 for k in (16,8,0)]
        gain=.982*(1-.84*n/32 if row['shade'] else 1)
        require(all(abs(col-base*gain)<2 for col,base in zip(channels,(237,205,164))),
                'Unexpected floor colour',channels,gain)
    else:
        require(px[10]>135,'Missing floor point',px[10])
        centre(10,*ref['probe'])
    if v in (8,9):
        require(px[4]>14000,'Missing side wall')
        require(px[5]>10000 if row['kind']=='corner' else px[5]==0,'Rear wall',px[5])
    elif v!=4:
        require(px[2]+px[3]+px[15]>12000,'Cabinet silhouette')
    if v in score.PLAN:
        require(px[12]>1150,'Missing viewport')
        if row['kind']=='crop' or row['kind']=='pan' and row['clock']>=55:
            require(px[15]>16000 and px[2]+px[3]==0,'Expected offscreen cabinet',px[15],px[2]+px[3])
        if v in (11,12,14):
            require(px[16]>40000,'Depth key')
    if row['id']==10 and row['length']==60:
        require(px[11]>1600,'Missing vertical control')
    if row['sweep']>=0:
        require(px[13]>600,'Missing direction guide')
    if row['id'] in (14,17,20,22,24,26):
        require(px[8]>800,'Missing open directions')
    require(px[32]>=1300,'Reference box')
    centre(32,84,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,probe=state['probe'],blocked=state['full'],
                inView=state['inside'],points=len(state['mask']),measured=trace['floorHits'],
                floorRgb=trace['floorRgb'] if v in score.DETAIL else None,
                chartBlocked=sum(trace['chart']) if trace['chart'] else None),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        if image(i,29)==image(i,30):
            flags.append([i,'Expected transition missing'])
    for i in (10,11,13,18,21,23,37,39,43,46,53):
        ticks=(0,20,40) if i==43 else (30,45,60) if i==46 else (0,30,60)
        if len({image(i,t) for t in ticks})<3:
            flags.append([i,'Movement not visible'])
    for a,b in (((5,29),(7,60)),((5,30),(55,30)),((3,60),(56,60)),
                ((17,60),(18,0)),((18,60),(19,0)),((18,30),(21,30)),((18,0),(21,60)),
                ((37,60),(38,0)),((47,60),(48,0)),((48,60),(49,0)),((49,60),(50,0))):
        if image(*a)!=image(*b):
            flags.append([a,b,'Fixed room changed'])
    for i in (5,7,27,28,55):
        a,b=at(i,0 if i==55 else 29),at(i,30)
        if a['pixels']!=b['pixels'] or a['floorHits']!=b['floorHits'] or a['floorRgb']==b['floorRgb']:
            flags.append([i,'Shading-only control failed'])
    return dict(contact=[ids[5,t] for t in (29,30)],lift=[ids[18,t] for t in (0,30,60)],
                gap=[ids[23,t] for t in (0,10,30,60)],corner=ids[26,60],
                density=[ids[31,t] for t in (29,30)],pan=[ids[37,t] for t in (0,54,55,60)],
                scope=[ids[49,t] for t in (29,30)],returnToContact=[ids[55,t] for t in (0,30,60)],
                note='The window filter removes off-screen hits only. The floor shader always samples 32 directions.')
