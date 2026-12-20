"""Read thickness from the actual lower cross-section. Do not infer hit rules."""
from base64 import b64decode
from math import isclose
import score202 as score

expected=score.expected


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and not report_model['collisionTested']
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert trace['cx']==trace['cz']==0 and trace['elevation']==90
    assert isclose(trace['span'],4.6,abs_tol=.00001)
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    flags=[]
    if b64decode(trace['probe'],validate=True)!=bytes([13,12 if a['through'] else 14,13,14]):
        flags.append([i,'Section probes'])
    for tag in range(3,23):
        if not pix[tag]:continue
        if inside[tag]!=pix[tag] or not (28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for tag in (3,4,13,14,21,22):
        if inside[tag]<600:flags.append([i,'Missing background or reference',tag])
    for tag in (3,4,5,6,13,14):
        if pix[tag] and (trace['right'][tag]>=540 if tag in (3,5,13) else trace['left'][tag]<540):
            flags.append([i,'Wrong side',tag])
    if (pix[5]>0)!=bool(a['marked']):flags.append([i,'Unmatched stamp'])
    if (pix[12]>0)!=a['through']:flags.append([i,'Rear stripes'])
    if pix[11]:flags.append([i,'Unexpected gap on left'])
    if a['through'] and pix[6]:flags.append([i,'Stamp remains over cutout'])
    if a['angle']==90 and a['marked'] and not a['through'] and not pix[6]:
        flags.append([i,'Right stamp missing'])
    if a['angle']==90 and not a['through'] and abs(pix[5]-pix[6])>160:
        flags.append([i,'Frontal mismatch'])
    if (4<=row['view']<=8)!=bool(pix[19] and pix[20]):flags.append([i,'Projection volume'])
    if row['view']>=10:
        deficit=a['section']*10*.00131*a['rightCut']*.0043*(1080/4.6)**2
        if abs(pix[13]-pix[14]-deficit)>490:
            flags.append([i,'Measured notch area',pix[13]-pix[14],deficit])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:flags.append('Orientation changed')
    def at(key):return trace[ids[key,60]]
    if at(15)['state']['marked']!=0 or at(16)['state']['marked']==0:
        flags.append('Projection onset')
    if at(48)['state']['solidRight']!=1 or not at(49)['state']['through']:
        flags.append('Breakthrough')
    if not 0<=at(41)['pixels'][6]<at(41)['pixels'][5]:
        flags.append('Check oblique occlusion')
    for pair in ((15,16),(18,20),(24,25),(27,28),(28,29),(30,32),(38,41),(48,49)):
        if len({hashes[f'{ids[k,60]:05}.png'] for k in pair})!=2:flags.append(['No contrast',pair])
    return dict(nearContact=40,penetration=140,depthMm=60,fullWidth=1210)
