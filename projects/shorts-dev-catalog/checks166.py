"""Check the tagged hands, paired garments, exported cells and animation timing."""
from base64 import b64decode
from math import isclose
import score166 as score

expected=score.expected


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['rightPeak']==[30,45]
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,0]
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1e-5)
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=a<=b for a,b in zip(inside,pix))
    probes=b64decode(trace['probe'],validate=True)
    assert len(probes)==4
    flags=[]
    for tag in range(2,23):
        if not pix[tag]:
            continue
        if inside[tag]!=pix[tag] or not(28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    states=expected(row)
    for side,(a,b) in enumerate(zip(states,trace['state']['panels'],strict=True)):
        assert all(a[k]==b[k] for k in a if k!='hands')
        base=side*10
        if inside[20+side]<3200 or inside[base+2]<1750:
            flags.append([i,'Lost body or box',side])
        for tag,show in [(6,not a['rig']), (7,not a['rig']), (8,a['mitt']), (9,a['spoon'])]:
            area=inside[base+tag]
            if (show and area<240) or (not show and area):
                flags.append([i,'Wardrobe',side,tag,area])
        for j in (0,1):
            assert all(isclose(val,b['hands'][j][axis],abs_tol=1e-4)
                       for axis,val in zip('xyz',a['hands'][j]))
            tag=base+(8 if j and a['mitt'] else 4+j)
            if not a['yaw'] and (probes[side*2+j]!=tag or inside[tag]<300):
                flags.append([i,'Hand',side,j,tag,probes[side*2+j],inside[tag]])
        if a['low'] and any(pix[base+k]%100 for k in range(2,10)):
            flags.append([i,'Broken 10-pixel grid',side])
    if row['view'] in (1,10,11):
        if pix[2:10]!=pix[12:20]:
            flags.append([i,'Costume changed geometry'])
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],probes=list(probes),
                moments=[v['moment'] for v in states],visible=inside[2:23]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def first(view,t):
        return next(i for i,r in enumerate(trace) if
                    (r['pose']['view'],r['pose']['clock'])==(view,t))
    for view in (9,15):
        cells={r['state']['panels'][1]['moment'] for r in trace if r['pose']['view']==view}
        if cells!=set(range(0,120,10)):
            flags.append(['Missing picture',view,sorted(cells)])
    for before,after in [(24,25),(36,37)]:
        if hashes[f'{ids[before,60]:05}.png']==hashes[f'{ids[after,60]:05}.png']:
            flags.append(['Lost change',before,after])
    for t,side in [(30,0),(45,1)]:
        sample=trace[first(14,t)]
        if sample['top'][10*side+5]>=sample['top'][10*(1-side)+5]:
            flags.append(['Unexpected hand height',t])
    return dict(images=12,size=48,peaks=[30,45])
