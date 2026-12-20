"""Proof uses the actual alpha masks of the boot, panel, marker and ground."""
from base64 import b64decode
from math import isclose
import score198 as score

expected=score.expected


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['spacingCm']==2
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert trace['cx']==trace['cz']==0 and trace['elevation']==68
    assert isclose(trace['span'],4.6,abs_tol=.00001)
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    flags=[]
    if b64decode(trace['probe'],validate=True)!=bytes([12,13,8]):
        flags.append([i,'Section probes'])
    for tag in range(1,15):
        if not pix[tag]:continue
        if inside[tag]!=pix[tag] or not (28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for tag in (1,5,6,7,8,12,13,14):
        if inside[tag]<225:flags.append([i,'Lost marker or sample surface',tag])
    for tag,h in ((7,1.478),(8,-1.22+a['snowHeight']*.0065+.103),(12,-1.22)):
        if abs(trace['top'][tag]-(540-h*1080/4.6))>3.5:
            flags.append([i,'Measured height mismatch',tag,trace['top'][tag]])
    for tag in (7,8):
        x=-.84 if 9<=row['view']<=16 else .144
        if abs((trace['left'][tag]+trace['right'][tag])/2-(539.5+x*1080/4.6))>2:
            flags.append([i,'Marker drift',tag])
    if 13<=row['view']<=16 and -117<=a['left']<=297 and not pix[9]:
        flags.append([i,'Missing edge'])
    if row['view'] in (1,2,3,4,7) and row['clock']==30 and pix[10]<300:
        flags.append([i,'No boot'])
    if row['view']==2 and row['clock']==30 and not pix[11]:
        flags.append([i,'Missing shadow'])
    if row['view'] in (5,6,8,11,12,13,14,15,16) and a['marked'] and pix[2]<50:
        flags.append([i,'No visible depression'])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:flags.append('Orientation changed')
    def at(key):return trace[ids[key,60]]['state']
    if at(45)['depth']!=80 or at(46)['first'] or at(50)['first'] or at(50)['marked']!=261:
        flags.append('Window failed')
    if [at(k)['depth'] for k in (51,52,53,54,55)]!=[80,40,20,1,0]:
        flags.append('Refill sequence')
    for pair in ((5,8),(12,14),(21,22),(45,46),(51,53)):
        if len({hashes[f'{ids[k,60]:05}.png'] for k in pair})!=2:flags.append(['No contrast',pair])
    return dict(depthMm=80,contactTick=30,lostTick=134,refilledTick=140,sectionZcm=-12)
