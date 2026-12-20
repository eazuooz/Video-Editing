"""Compare actual tank surfaces and projected anchors with the independent metre model."""
from math import isclose
import re

import score158 as score


def _verify_vessel(i,actual,expected):
    assert actual.keys()==expected.keys()
    for key,value in expected.items():
        if key in ('contacts','aligned'):
            assert actual[key]==value,(i,key,actual[key],value)
            continue
        a,b=(actual[key],value) if isinstance(value,list) else ([actual[key]],[value])
        tol=.0015 if key in ('screenPosts','screenMarks','tipXY') else .000025
        assert len(a)==len(b) and all(isclose(x,y,abs_tol=tol) for x,y in zip(a,b)),(i,key,a,b)


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    vessels=score.expected(row)['vessels']
    assert len(trace['profiles'])==len(trace['brightCaps'])==len(vessels)
    assert all(re.fullmatch('[0-9a-f]{64}',s) for s in trace['profiles'])
    for a,b in zip(trace['state']['vessels'],vessels,strict=True):
        _verify_vessel(i,a,b)
    px,safe,paint,x0,y0,x1,y1=(trace[k] for k in ('pixels','safe','paint','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,paint,x0,y0,x1,y1))
    assert all(type(x)==int and x>=0 for x in px+safe+paint)
    assert sum(px)==1080**2 and sum(safe)==1024*780
    issues=[]
    def require(ok,reason,*more):
        if not ok:
            issues.append([i,reason,*more])
    def box(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def coverage(tag,required,lo,hi=1080**2):
        if required:
            require(lo<=px[tag]<=hi,'Coverage',tag,px[tag],lo,hi)
        else:
            require(not px[tag],'Unexpected pixels',tag,px[tag])
    def point(tag,xy):
        require(abs(x0[tag]+x1[tag]+1-2*xy[0])<3 and abs(y0[tag]+y1[tag]+1-2*xy[1])<3,
                'Marker moved',tag,xy,box(tag))
    paired=len(vessels)==2
    for tag in range(1,40):
        require(px[tag]==safe[tag],'Guide overlap',tag,px[tag],safe[tag])
        require(paint[tag]<=px[tag],'Invalid colour count',tag,paint[tag])
        if px[tag]==0:
            continue
        x,y,r,b=box(tag)
        require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                'Panel bounds',tag,box(tag))
        if tag<32 and paired:
            require(y>=247 and (r<536 if tag<16 else x>=544),'Wrong bay or label overlap',tag,box(tag))
    for j,f in enumerate(vessels):
        base=16*j
        scale=row['scale']
        detail=row['detail']
        coverage(base+1,True,25000)
        coverage(base+2,detail>=2,500)
        coverage(base+3,detail>=3,900)
        coverage(base+4,True,300)
        coverage(base+5,detail==1,1400)
        coverage(base+14,row['axis']!=0,850)
        if detail==0:
            expected=12*scale**2
            require(px[base+1]==expected,'Incorrect section area',base+1,px[base+1],expected)
            cx=score.CENTRES[j] if paired else 540
            z,y=f['side'][::2],f['side'][1::2]
            bounds=[cx+scale*min(z),score.GROUND-scale*max(y),
                    cx+scale*max(z)-1,score.GROUND-scale*min(y)-1]
            require(box(base+1)==bounds,'Incorrect profile',base+1,box(base+1),bounds)
        if detail>=2:
            require(trace['brightCaps'][j]>=300,'Gold cap not clear',j,trace['brightCaps'][j])
            x,y=f['tipXY']
            tag=base+2
            require(x0[tag]-2<=x<=x1[tag]+2 and y0[tag]-2<=y<=y1[tag]+2,
                    'Cap projection',tag,[x,y],box(tag))
        if detail>=3:
            require(paint[base+3]>=800,'Orange band not clear',base+3,paint[base+3])
        for n in range(4):
            ring=base+6+n
            dot=base+10+n
            coverage(ring,row['marks']>=1,650,1190)
            coverage(dot,row['marks']==2,340,410)
            if row['marks']>=1:
                point(ring,f['screenPosts'][2*n:2*n+2])
                require(paint[ring]>=390,'White ring not clear',ring,paint[ring])
            if row['marks']==2:
                point(dot,f['screenMarks'][2*n:2*n+2])
                require(paint[dot]>=225,'Mount colour not clear',dot,paint[dot])
    if not paired:
        require(not sum(px[16:32]),'Unexpected second tank')
    elif row['detail']==0:
        same=trace['profiles'][0]==trace['profiles'][1]
        require(same==(row['modes']==[1,2]),'Profile comparison',same)
    coverage(32,True,1800)
    coverage(35,bool(row['selected']),1500)
    for tag,xy in ((33,(48,177)),(34,(1032,906))):
        coverage(tag,True,144,144)
        point(tag,xy)
    require(abs((x0[32]+x1[32])/2-105)<18 and abs((y0[32]+y1[32])/2-862)<18,
            'Reference crate',box(32))
    return dict(index=i,pose=row,profiles=trace['profiles'],bodies=[box(j*16+1) for j in range(len(vessels))],
                caps=trace['brightCaps'],contacts=[f['contacts'] for f in vessels],
                aligned=[f['aligned'] for f in vessels],visible=px,paint=paint),issues


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Unstable vertical orientation'])
    def pair(i,t=60):
        return trace[ids[i,t]]['profiles']
    for i in score.SWITCH:
        if hashes[f'{ids[i,29]:05}.png']==hashes[f'{ids[i,30]:05}.png']:
            flags.append([i,'Expected transition absent'])
    if pair(4,29)==pair(4,30) or pair(16,29)==pair(16,30):
        flags.append(['Missing swap'])
    if not (pair(26)[1]==pair(41)[0]==pair(41)[1]==pair(54)[0]==pair(54)[1]!=pair(26)[0]):
        flags.append(['Control profiles disagree'])
    for i in (36,37,38):
        if len({hashes[f'{ids[i,t]:05}.png'] for t in (0,30,60)})!=3:
            flags.append([i,'Missing lift, turn or set-down'])
    for i,j in ((36,37),(37,38)):
        if hashes[f'{ids[i,60]:05}.png']!=hashes[f'{ids[j,0]:05}.png']:
            flags.append([i,j,'Pose discontinuity'])
    if pair(44)[0]==pair(44)[1] and hashes[f'{ids[41,60]:05}.png']==hashes[f'{ids[42,60]:05}.png']:
        flags.append(['Cap reveal absent'])
    return dict(swapAt=[ids[16,t] for t in (29,30)],matchingBodyMasks=pair(41),
                rotation=[ids[i,60] for i in (36,37,38)],capReveal=ids[42,60],
                mounts=ids[53,60],unit='Outer body only, metre scale fixed within each comparison')
