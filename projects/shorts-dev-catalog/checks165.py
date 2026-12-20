"""Check 3D joint and cloth coordinates independently of the measured front-view masks."""
from math import dist, isclose
import score165 as score


def verify(actual,wanted,tolerance=.0001):
    if isinstance(wanted,dict):
        assert actual.keys()==wanted.keys()
        for k,v in wanted.items():
            verify(actual[k],v,.002 if k in ('screen','controls') else tolerance)
    elif isinstance(wanted,list):
        assert len(actual)==len(wanted)
        for a,b in zip(actual,wanted,strict=True):
            verify(a,b,tolerance)
    else:
        assert type(actual) in (float,int) and isclose(actual,wanted,abs_tol=tolerance),(actual,wanted)


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert report['vertices']==72 and report['triangles']==128
    verify(trace['state'],score.expected(row))
    px,safe,paint,x0,y0,x1,y1=(trace[k] for k in ('pixels','safe','paint','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,paint,x0,y0,x1,y1))
    assert all(type(n)==int and n>=0 for n in px+safe+paint)
    assert sum(px)==1080**2 and sum(safe)==1024*780
    flags=[]
    def require(ok,reason,*info):
        if not ok:
            flags.append([i,reason,*info])
    def box(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def centre(tag,x,y,tol=1.5):
        require(abs(x0[tag]+x1[tag]+1-2*x)<2*tol and abs(y0[tag]+y1[tag]+1-2*y)<2*tol,
                'Projected marker',tag,[x,y],box(tag))
    allowed=set()
    def area(tag,lo,hi=1080**2):
        allowed.add(tag)
        require(lo<=px[tag]<=hi,'Mask coverage',tag,px[tag],lo,hi)
    v=row['view']
    arms=trace['state']['arms']
    ctrl=trace['state']['controls']
    for j,f in enumerate(arms):
        base=j*12
        if row['sleeve']:
            area(base+1,8500)
        for k in (2,3):
            area(base+k,2450)
            require(paint[base+k]>1250,'Bone colour',base+k,paint[base+k])
        marks=f['screen']
        for n in range(3):
            area(base+4+n,1450)
            centre(base+4+n,*marks[2*n:2*n+2])
        if row['pair']:
            area(9,380)
            for n in (0,1):
                area(7+n,1040,1210)
                require(paint[7+n]>500,'Edge dots',7+n,paint[7+n])
                centre(7+n,*marks[6+2*n:8+2*n])
        if row['modes'][j] in (1,2):
            area(10,1400)
            area(11,2400)
    if v in (4,5,6):
        for tag,minimum in ((25,72000),(26,2500),(27,1850),(28,15600)):
            area(tag,minimum)
        cy=830-ctrl[0]-165
        centre(26,359,cy-60)
        require(abs(y1[27]-cy-81)<3,'Mouth centre',box(27))
        require(abs(y0[27]-(cy+69-ctrl[2]))<5,'Mouth corners',box(27))
    if v==16:
        area(25,2800)
        area(26,13000)
        area(27,4900)
        centre(27,*ctrl[:2])
    if v==17:
        area(25,4100)
        area(26,13000)
        area(27,4900)
        area(28,13000)
        area(29,4900)
        centre(27,271+ctrl[0],421)
        centre(29,875,494+ctrl[1])
    if v in (14,15):
        area(30,1900)
    area(32,1300)
    centre(32,84,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        area(tag,144,144)
        centre(tag,x,y)
    for tag in range(1,40):
        require(px[tag]==safe[tag],'Guide clipping',tag,px[tag],safe[tag])
        require(paint[tag]<=px[tag],'Invalid colour count',tag)
        if not px[tag]:
            continue
        require(tag in allowed,'Unexpected elements',tag)
        x,y,r,b=box(tag)
        require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                'Safe bounds',tag,box(tag))
        if v in (14,15) and tag<=24:
            require(y>336 and (r<532 if tag<13 else x>=547),'Wrong comparison bay',tag,box(tag))
        if v==17 and tag in (25,26,27,28,29):
            require(y>=240,'Module title overlap',tag,box(tag))
    return dict(index=i,pose=row,controls=ctrl,visible=px,paint=paint,
                arms=[{k:f[k] for k in ('joints','screen','seam','cuff','lift','bend','miss')} for f in arms]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Inconsistent workbench orientation'])
    def at(i,t=60,j=0):
        return trace[ids[i,t]]['state']['arms'][j]
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in (5,9,12,13,16,17,18,19,20,22,25,31,34,37,44,46,49,52,55,56):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Motion missing'])
    for a,b in ((13,14),(16,17),(22,23),(25,26),(29,30),(31,32),(34,35),
                (37,38),(39,40),(40,41),(44,45),(45,46),(49,50),(52,53),(55,56)):
        if image(a,60)!=image(b,0):
            flags.append([a,b,'Unexpected discontinuity'])
    if image(40,29)==image(40,30):
        flags.append([40,'Assignment correction missing'])
    verify(at(5)['joints'],at(56)['joints'])
    verify(at(35),at(41))
    good,bad=at(35),at(38)
    verify(good['joints'],bad['joints'])
    changed=[v for v in range(72) if dist(good['vertices'][3*v:3*v+3],bad['vertices'][3*v:3*v+3])>.0001]
    if changed!=[68] or [j for j in range(72) if good['weights'][j]!=bad['weights'][j]]!=[68]:
        flags.append(['Wrong cuff influence',changed])
    verify(at(47)['vertices'],at(47,j=1)['vertices'])
    verify([at(44)['bend'],at(44,j=1)['bend']],[45.,0.])
    return dict(correctedAt=[ids[40,29],ids[40,30]],changed=changed,
                earlyShorteningCm=at(37,8)['cuff'],
                cuffCm=[a['cuff'] for a in (good,bad,at(41))],seamCm=[at(30)['seam'],at(32)['seam']],
                reachErrorCm=at(11)['miss'],sameEnd=ids[47,60],
                scope='3D distances between marked vertices. A stretched edge keeps its two neighbours.')
