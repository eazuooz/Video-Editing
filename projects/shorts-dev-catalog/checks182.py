"""Match visible water, lamp and roof controls to measurements from the independent model."""
from base64 import b64decode
from math import atan2,cos,degrees,isclose,sin
import score182 as score

expected=score.expected
PITCH=atan2(1.55,9)


def project(x,y,z):
    depth=(z+9)*cos(PITCH)-(y-4.2)*sin(PITCH)
    h=(z+9)*sin(PITCH)+(y-4.2)*cos(PITCH)
    scale=9.1325*1080/(12.2*depth)
    return 539.5+scale*x,539.5-scale*h


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['underAt40']==[20,0]
    assert trace['orientation'] in (-1,1) and trace['parcels']==1
    assert trace['cx']==0 and trace['cz']==-9 and isclose(trace['span'],12.2,abs_tol=.00001)
    assert isclose(trace['elevation'],degrees(PITCH),abs_tol=.00001)
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    box,lamp=b64decode(trace['probe'],validate=True)
    flags=[]
    if box not in (5,10,12) or lamp not in (6,10,12):
        flags.append([i,'Anchor',box,lamp])
    for tag in range(5,17):
        if not pix[tag]:continue
        if inside[tag]!=pix[tag] or not(28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    marked=a['total']<=2
    need={5:True,6:True,7:row['roof'],8:row['mirror'],9:row['pool'],10:not marked,
          13:marked,14:a['total']==2,15:marked and row['clock']>=40,16:a['total']==2 and row['clock']>=30}
    for tag,visible in need.items():
        if (visible and inside[tag]<(300 if tag<=10 else 36)) or (not visible and pix[tag]):
            flags.append([i,'Visibility',tag,inside[tag],visible])
    for tag,key in ((11,'rings'),(12,'sparks')):
        if (not a[key] and pix[tag]) or (a[key]>=4 and not inside[tag]):
            flags.append([i,'Surface response',key,a[key],inside[tag]])
    if marked:
        for tag,pos in [(13,(1,a['first']*.001,-.87)),(14,(-1.2,a['y2']*.001,.2))][:a['total']]:
            x,y=project(*pos)
            if (abs(x-(trace['left'][tag]+trace['right'][tag])/2)>3 or
                not trace['top'][tag]<=y<=trace['bottom'][tag] or abs(trace['bottom'][tag]-y)>14):
                flags.append([i,'Drop projection',tag,x,y])
    if row['mirror']:
        x,y=project(.840,.021,-2.414)
        if not (trace['left'][8]<=x<=trace['right'][8] and trace['top'][8]<=y<=trace['bottom'][8]):
            flags.append([i,'Lamp reflection',x,y])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:flags.append('Orientation changed')
    def at(key,t=60):
        return trace[ids[key,t]]
    under=[at(k)['state']['under'] for k in (47,50)]
    if under!=[20,0]:flags.append(['Roof test',under])
    if at(13)['pixels'][16]==0 or at(13)['pixels'][15] or not at(14)['pixels'][15]:
        flags.append('Missing staggered arrivals')
    if not at(37)['pixels'][11] or not at(40)['pixels'][12]:
        flags.append('Missing impact evidence')
    for pair in ((26,29),(29,32),(32,35),(37,40),(47,50),(53,56)):
        if len({hashes[f'{ids[k,60]:05}.png'] for k in pair})!=2:flags.append(['No contrast',pair])
    return dict(under=under,arrivalTicks=[30,40],reflectionMm=[840,-2414])
