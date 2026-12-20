"""Visibility checks. Distinguish drawn robot fragments from changed RGB pixels."""
from math import isclose
import paint145 as model
import score145 as score


def compare(actual,want,key='reading'):
    if isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),(key,actual,want)
        for k,v in want.items():
            compare(actual[k],v,key+'.'+k)
    elif isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),(key,actual,want)
        for j,v in enumerate(want):
            compare(actual[j],v,f'{key}[{j}]')
    elif type(want)==float:
        assert type(actual) in (int,float) and isclose(actual,want,abs_tol=.00012),(key,actual,want)
    else:
        assert type(actual)==type(want) and actual==want,(key,actual,want)


def expected(row):
    want=score.expected(row)
    f=score.frame(row)
    area=0.
    for tag,(l,t,r,b) in score.bounds(row).items():
        assert 65<=l<r<=1015 and 260<=t<b<=859,(row,tag,l,t,r,b)
        area+=(r-l)*(b-t)
    view=f['views'][score.camera(row)]
    assert isclose(area/row['scale']**2,view['projectedRobotM2'])
    for rect in ([f['patch']] if f['patch'] else [])+f['shadowRects']:
        x0,z0,x1,z1=rect
        l,t=score.project(row,x0,0,z1)
        r,b=score.project(row,x1,0,z0)
        assert 65<=l<r<=1015 and 260<=t<b<=859
    return want


def assess(row,i,trace,report_model):
    assert not report_model['rendered'] and not report_model['gameInternals']
    want=expected(row)
    compare(trace['pose'],row,'pose')
    compare(trace['state'],want,'state')
    f=score.frame(row)
    camera=score.camera(row)
    view=f['views'][camera]
    scale=row['scale']
    compare([trace[k] for k in ('cx','cz','span','elevation')],
            [row['cx'],0.,1080/scale,report_model['cameras'][camera]['elevation']],'camera')
    compare(trace['seconds'],row['clock']/model.HZ,'seconds')
    assert trace['frame']==i and trace['buckets']==1 and trace['orientation'] in (-1,1)
    pixels,safe=trace['pixels'],trace['safe']
    assert sum(pixels)==1080**2 and sum(safe)==1024*780
    assert all(len(trace[k])==32 for k in ('pixels','safe','left','right','top','bottom'))
    assert all(0<=a<=b for a,b in zip(safe,pixels))
    flags=[]
    def check(ok,*msg):
        if not ok:
            flags.append([i,*msg])
    def center(t,x,y,dx=2,dy=2):
        a=(trace['left'][t]+trace['right'][t]+1)*.5
        b=(trace['top'][t]+trace['bottom'][t]+1)*.5
        check(abs(a-x)<=dx and abs(b-y)<=dy,'Projection',t,a,b,x,y)
    check(trace['badRGB']==0,'Unexpected colour',trace['badRGB'])
    for t in (2,3,4,6,7,8,9,10,11,30,31):
        check(pixels[t]==safe[t],'Margin',t,pixels[t],safe[t])
    for t,y in ((30,201),(31,898)):
        check(safe[t]>=225,'Calibration mark',t)
        center(t,1011,y)
    check(safe[2]>=700 and safe[3]>=150,'Bucket and swatch',safe[2:4])
    center(2,134,209,16,21)
    faces=score.bounds(row)
    for tag in range(8,12):
        if tag not in faces:
            check(not pixels[tag],'Unexpected face',tag,pixels[tag])
            continue
        l,t,r,b=faces[tag]
        width,height=r-l,b-t
        edges=[trace[k][tag]+int(k in ('bottom','right')) for k in ('left','top','right','bottom')]
        if min(width,height)>1 or pixels[tag]:
            check(max(abs(a-b) for a,b in zip(edges,faces[tag]))<=1.05,'Face bounds',tag,edges,faces[tag])
        check(abs(pixels[tag]-width*height)<=width+height+3,'Drawn face area',tag,pixels[tag],width*height)
    measures=dict(projectedRobotM2=sum(pixels[8:12]),blockedPaintM2=trace['blockedPaint'],
                  litPaintM2=trace['paintSeen'],topContrastM2=trace['changedTop'],
                  sideContrastM2=trace['changedSide'],exposedShadowM2=trace['changedShade'])
    measures['changedM2']=sum(trace[k] for k in ('changedTop','changedSide','changedShade'))
    for label,actual in measures.items():
        ideal=view[label]*scale**2
        # Permit subpixel rounding at moving edges, never manufacture a
        # difference in a zero-contrast pose. Check integer anchors below.
        tolerance=0 if ideal==0 else 3.8*scale
        check(abs(actual-ideal)<=tolerance,'Projected area',label,actual,round(ideal,2))
    check(trace['changedShade']==pixels[7] and trace['changedSide']==pixels[9]+pixels[11],
          'Side or shadow missing')
    check(trace['paintSeen']==pixels[6],'Paint fragment count')
    check(trace['changedTop']<=pixels[8]+pixels[10],'Unmatched top count')
    return dict(frame=i,id=row['id'],view=row['view'],clock=row['clock'],case=score.name(row),
                camera=camera,state=trace['state'],measuredPixels=measures,
                expectedAreas=view,coverage=f['coverage'],visible=safe[2:12]),flags


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Readback orientation changed')
    def same(a,b):
        return hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']
    for i,v in score.VIEWS.items():
        if (score.VIEWS.get(i+1)==v and i not in (28,31,51)) or i in (14,17,26,29,38,41):
            if not same((i,60),(i+1,0)):
                flags.append([i,'Unexpected discontinuity'])
    for a,b in ((7,8),(8,9),(16,17),(17,20),(29,31),(11,35)):
        if not same((a,60),(b,60)):
            flags.append([a,b,'Raw RGB should match'])
    for a,b in ((9,11),(14,15),(15,16),(20,21),(26,27),(28,29),(31,32),
                (36,38),(39,40),(41,44),(45,46),(47,48),(48,49),(51,52)):
        if same((a,60),(b,60)):
            flags.append([a,b,'Unchanged before/after'])
    def end(i):
        return trace[ids[i,60]]
    def parts(i):
        t=end(i)
        return [t[k] for k in ('changedTop','changedSide','changedShade')]
    observed=dict(approach=[parts(i)[0] for i in (14,15,16,17)],
                  hiddenBody=sum(end(20)['pixels'][8:12]),sides=[parts(i)[1] for i in (26,28)],
                  sameTop=parts(29),whiteTop=parts(32),deposited=end(44)['state']['patch'],
                  whiteTip=parts(45),retracted=parts(47),folded=parts(50),
                  shadowOff=parts(51),shadowOn=parts(52))
    anchors=dict(approach=[19200,640,0,0],hiddenBody=40800,sides=[6480,58320],
                 sameTop=[0,0,0],whiteTop=[86400,0,0],deposited=[-.6,-.6,2.4,.6],
                 whiteTip=[5400,0,0],retracted=[0,0,0],folded=[0,6480,0],
                 shadowOff=[0,0,0],shadowOn=[0,0,10800])
    for key in anchors:
        if key=='deposited':
            compare(observed[key],anchors[key],'paint strip')
        elif observed[key]!=anchors[key]:
            flags.append(['Pixel anchor',key,observed[key],anchors[key]])
    return observed
