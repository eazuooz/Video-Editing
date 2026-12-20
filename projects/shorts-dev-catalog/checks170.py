"""Compare the actual Unity masks against independent switch and print counts."""
from base64 import b64decode
from math import isclose
import score170 as score

expected=score.expected


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['patterns']==256
    assert trace['orientation'] in (-1,1) and trace['parcels']==1
    assert trace['cx']==trace['cz']==0 and isclose(trace['span'],10.8,abs_tol=.00001)
    assert trace['elevation']==72 and isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    probes=b64decode(trace['probe'],validate=True)
    flags=[]
    if probes!=bytes(range(6,14)):
        flags.append([i,'Lost switch centre',list(probes)])
    for tag in range(2,32):
        if not pix[tag]:
            continue
        if inside[tag]!=pix[tag] or not(28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for tag,minimum in [(3,1500),(4,1800),(5,2000),*[(6+j,2500) for j in range(8)]]:
        if inside[tag]<minimum:
            flags.append([i,'Lost part',tag,inside[tag]])
    for j,bit in enumerate(a['bits']):
        tag=6+j
        mid=(trace['top'][tag]+trace['bottom'][tag])/2
        if abs(mid-(490 if bit else 555))>17:
            flags.append([i,'Switch position',j,mid])
    for tag,shown in [(15,a['blocked']),(16,a['stamps']>0),(17,a['stamps']>=0),
                      (19,row['mode']=='extend'),(20,a['reward']),(21,a['carry'])]:
        if bool(inside[tag])!=bool(shown):
            flags.append([i,'Marker',tag,inside[tag]])
    if a['stamps']>0 and inside[16]<a['stamps']*36:
        flags.append([i,'Insufficient stamp area'])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a,probe=list(probes)),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def end(n):
        return trace[ids[n,60]]
    for cue,value in [(7,1),(10,2),(12,3),(14,4),(17,128),(18,127),(20,255),(23,0),
                      (29,256),(30,0),(33,255),(40,0),(43,0),(45,255),(47,0),(53,0)]:
        if end(cue)['state']['visible']!=value:
            flags.append(['Wrong readout',cue])
    if end(47)['safe'][16]<=end(45)['safe'][16]:
        flags.append('Stamp grid missing')
    if end(54)['left'][5]-end(52)['left'][5]<460:
        flags.append('Reward failed to move')
    for before,after in ((6,7),(12,14),(26,29),(29,30),(31,33),(47,49),(52,54)):
        if hashes[f'{ids[before,60]:05}.png']==hashes[f'{ids[after,60]:05}.png']:
            flags.append(['Lost contrast',before,after])
    return dict(full=255,expanded=256,rewardAt=100,unguardedPrints=256)
