"""Independent depth, timing and visible-mask checks on retained 1080 px native frames."""
from math import acos, isclose, pi, sqrt

import score162 as score


def unoccluded(x):
    """Area of the smaller front-view projection outside the opaque disc, before sampling."""
    gap=abs(x)*score.SCALE
    r,R=.08*score.SCALE,.12*score.SCALE
    if gap<=R-r:
        return 0.
    area=pi*r*r
    if gap>=R+r:
        return area
    a=acos((gap*gap+r*r-R*R)/(2*gap*r))
    b=acos((gap*gap+R*R-r*r)/(2*gap*R))
    return area-r*r*a-R*R*b+.5*sqrt((R+r-gap)*(gap+r-R)*(gap+R-r)*(gap+r+R))


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    expected=score.expected(row)
    lanes=expected['lanes']
    assert trace['state'].keys()==expected.keys()
    for actual,want in zip(trace['state']['lanes'],lanes,strict=True):
        assert actual.keys()==want.keys()
        for key,v in want.items():
            w=actual[key]
            if type(v)==bool or key in ('examined','catchTick','separateCount'):
                assert type(v)==type(w) and w==v,(i,key,w,v)
            else:
                assert isclose(w,v,abs_tol=.002 if key.startswith(('side','hand')) else .00002),(i,key,w,v)
    px,safe,paint,x0,y0,x1,y1=(trace[k] for k in ('pixels','safe','paint','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,paint,x0,y0,x1,y1))
    assert all(type(n)==int and n>=0 for n in px+safe+paint)
    assert sum(px)==1080**2 and sum(safe)==1024*780
    issues=[]
    def require(ok,reason,*more):
        if not ok:
            issues.append([i,reason,*more])
    def box(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def centre(tag,x,y,tolerance=1.5):
        require(abs(x0[tag]+x1[tag]+1-2*x)<2*tolerance and abs(y0[tag]+y1[tag]+1-2*y)<2*tolerance,
                'Projected centre',tag,[x,y],box(tag))
    def area(tag,minimum,maximum=1080**2):
        require(minimum<=px[tag]<=maximum,'Mask coverage',tag,px[tag],minimum,maximum)
    visible=set(range(1,3*len(lanes)+1))|{32,33,34}
    if row['focus']>=0:
        visible.add(35)
        area(35,744,744)
        centre(35,100,score.Y[len(lanes)][row['focus']]-29)
    for j,f in enumerate(lanes):
        tag=3*j+1
        y=score.Y[len(lanes)][j]
        area(tag,4200,8000)
        area(tag+1,3300,14500)
        centre(tag,f['sideX'],f['sideY'],2)
        require(paint[tag]>2000 and paint[tag+1]>950,'Spool or catch colour',j,paint[tag:tag+2])
        require(y0[tag]>=y-115 and y1[tag]<y+69,'Row overlap',tag,box(tag))
        if f['caught']:
            require(x0[tag+1]==127 and x1[tag+1]==264,'Catch halo',tag,box(tag+1))
    if len(lanes)==1:
        f=lanes[0]
        visible.update((10,11))
        area(11,17900,18250)
        centre(11,*score.HAND)
        require(paint[11]>17500,'Occluder colour',paint[11])
        target=unoccluded(f['x'])
        require(abs(px[10]-target)<=130,'Disc occlusion',px[10],target)
        if target==0:
            area(10,0,0)
        if f['separated']:
            centre(10,f['handX'],f['handY'])
            require(x0[10]>x1[11]+1 and paint[10]>4300,'Clear gap',box(10),box(11))
        if row['view']>=15:
            visible.update((12,13))
            area(12,350,410)
            centre(12,f['handX'],861)
            area(13,100,245)
            if f['separated']:
                visible.add(14)
                area(14,1260,1260)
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
        require(tag in visible,'Unexpected tag',tag)
        x,y,r,b=box(tag)
        require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                'Safety margin',tag,box(tag))
        if tag<=3*len(lanes):
            baseline=score.Y[len(lanes)][(tag-1)//3]
            minimum=252 if len(lanes)==1 else baseline-75
            require(minimum<=y and b<=baseline+75,'Label collision',tag,box(tag))
    return dict(index=i,pose=row,lanes=lanes,visible=px,paint=paint,side=[box(3*j+1) for j in range(len(lanes))],
                projectedPixels=px[10:12],frontBoxes=[box(k) for k in (10,11)]),issues


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Inconsistent camera orientation'])
    counts={}
    for v in (16,17):
        first={}
        for (i,t),j in ids.items():
            if score.VIEWS[i]!=v:
                continue
            k=score.pose(i,t)['clock']
            first.setdefault(k,j)
        assert set(first)==set(range(91))
        clear=[]
        for k in range(91):
            r=trace[first[k]]
            f=r['state']['lanes'][0]
            disjoint=r['pixels'][10]>0 and r['left'][10]>r['right'][11]+1
            if disjoint:
                clear.append(k)
            if disjoint!=f['separated'] or f['separateCount']!=len(clear):
                flags.append([v,k,'Measured separation disagrees with clock'])
        target=[] if v==16 else list(range(22,78))
        if clear!=target:
            flags.append([v,'Wrong disjoint frames',clear])
        counts[str(v)]=dict(indices=[first[k] for k in range(91)],clear=clear,catchExcluded=90)
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    # D14 adds the blue axial marker at the last pose of D13.
    if image(41,60)==image(42,0):
        flags.append([41,42,'Missing depth control marker'])
    for a,b in ((11,12),(48,49),(49,50),(51,52),(52,53)):
        if image(a,60)!=image(b,0):
            flags.append([a,b,'Unintended camera or pose change'])
    for i in (6,8,11,14,19,20,23,28,29,32,41,44,48,49,50,51,52,53):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Expected motion absent'])
    return dict(compare=counts,unit='60 Hz, t=0 through 89. Hand disc radius 12 cm. Yo-yo radius 8 cm.',
                scope='The model uses a parallel view, not actual gameplay visibility.')
