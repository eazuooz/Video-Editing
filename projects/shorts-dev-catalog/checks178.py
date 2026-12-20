"""Verify camera, contact, parcel, sight direction and transition in the captured pixels."""
from base64 import b64decode
from math import isclose
import score178 as score

expected=score.expected


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['ankleShiftMm']==[120,0]
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert trace['cx']==0 and trace['cz']==0 and isclose(trace['span'],5.2,abs_tol=.00001)
    assert trace['elevation']==12 and isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    probes=b64decode(trace['probe'],validate=True)
    flags=[]
    if probes!=bytes((6,7,8,9)):
        flags.append([i,'Shoe or visor',list(probes)])
    for tag in range(2,32):
        if not pix[tag]:continue
        if inside[tag]!=pix[tag] or not(28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for j,key in enumerate(('left','right')):
        for tag,minimum in [(4,7000),(6,850),(8,1400),(10,740),(12,75),(14,2000)]:
            if inside[tag+j]<minimum:
                flags.append([i,'Lost part',tag+j,inside[tag+j]])
        if (inside[17+j]>0)!=a['search']:
            flags.append([i,'Missing selection',key])
        for tag,mm in ((6,row[key]['toe']+39),(8,row[key]['hip']),(10,row[key]['wristX'])):
            x=(trace['left'][tag+j]+trace['right'][tag+j])*.5
            goal=539.5+((j-.5)*2.6+mm*.001)*1080/5.2
            if abs(goal-x)>3:
                flags.append([i,'Centre mismatch',tag+j,x,goal])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def at(i,tick=60):
        return trace[ids[i,tick]]
    def delta(tag,start,end):
        return end['left'][tag]-start['left'][tag]
    start,end=at(3,0),at(5)
    offsets=[delta(tag,start,end) for tag in (6,7,8,9)]
    if any(abs(a-b)>2 for a,b in zip(offsets,[25,0,25,25])):
        flags.append(['Lost ground contrast',offsets])
    for tag in (12,13):
        if delta(tag,start,end)!=0:flags.append(['Moving marker',tag])
    if delta(8,at(27,0),at(27))<13 or delta(9,at(27,0),at(27))!=0:
        flags.append('Abrupt switch missing')
    if abs(delta(9,at(27),at(28))-15)>2:
        flags.append('Eight tick blend missing')
    for first,second in ((3,5),(7,8),(27,28),(51,52)):
        if hashes[f'{ids[first,60]:05}.png']==hashes[f'{ids[second,60]:05}.png']:
            flags.append(['Lost contrast',first,second])
    return dict(shiftInPixels=offsets,unlockedMm=120,fixedMm=0,blendTicks=8)
