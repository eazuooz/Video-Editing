"""Compare shader readback, two tile edges, and the actual side face with the CPU model."""
from base64 import b64decode
from math import isclose
import score190 as score
import brick190 as model

expected=score.expected


def reference(row,j,k):
    mode=row['caseName'].split(':')[j]
    if row['view']==3:mode='plain'
    pixel=model.sample((.08,.92)[k],.5,row['clock'],mode)
    if mode in ('map','decoded'):return pixel['rgb']
    gain=100 if mode in ('sticker','albedo') else pixel['gain']
    return [round(v*gain/100) for v in (231,103,60)]


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['edgeMm']==[125,304]
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert trace['cx']==trace['cz']==trace['elevation']==0 and isclose(trace['span'],3.94,abs_tol=.00001)
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    samples=b64decode(trace['probe'],validate=True)
    assert len(samples)==16
    flags=[]
    for tag in range(5,15):
        if not pix[tag]:continue
        if inside[tag]!=pix[tag] or not(28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for j,m in enumerate(row['caseName'].split(':')):
        for k in range(2):
            start=8*j+4*k
            rgba=samples[start:start+4]
            rgb=reference(row,j,k)
            if rgba[3]!=7+j or max(abs(w-v) for w,v in zip(rgb,rgba))>2:
                flags.append([i,'Tile normal',j,k,list(rgba),rgb])
        for tag,min_area in ((5+j,550),(7+j,6000),(11+j,200),
                             (13+j,150 if m in ('arrows','decoded') else 0)):
            if inside[tag]<min_area or (not min_area and pix[tag]):
                flags.append([i,'Visibility',tag,inside[tag],min_area])
        end=7+j
        t=row['clock']
        if m=='carved' and t:
            if t>=3 and not pix[9+j]:flags.append([i,'Side missing',j])
            if pix[9+j]:end=9+j
        elif pix[9+j]:flags.append([i,'Unexpected depth',j])
        w=trace['right'][end]-trace['left'][7+j]+1
        target=model.frame(m,t)['width']*1080/3940
        if abs(w-target)>3:flags.append([i,'Width',j,w,target])
        x=(trace['right'][11+j]+trace['left'][11+j])/2
        if abs(x-539.5-((j*2-1)*.87+(t-30)*.4/30)*1080/3.94)>2:
            flags.append([i,'Lamp',j,x])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:flags.append('Orientation changed')
    def at(key):
        return trace[ids[key,60]]
    if at(44)['pixels'][10] or not at(47)['pixels'][10]:flags.append('Missing silhouette contrast')
    for pair in ((5,8),(23,26),(29,30),(30,31),(44,47)):
        if len({hashes[f'{ids[k,60]:05}.png'] for k in pair})!=2:flags.append(['No contrast',pair])
    return dict(edgeMm=model.report()['edgeMm'],sampleLocations=[.08,.92],readbackSamples=4*len(trace))
