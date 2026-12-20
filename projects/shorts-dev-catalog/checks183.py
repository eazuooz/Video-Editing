"""Validate mask readback, vertex root lookups, motion and the second view."""
from functools import lru_cache
from math import isclose

import mow183 as model
import score183 as score


@lru_cache(None)
def reference():
    return model.report()


def expected(row):
    f=score.frame(row)
    point=f['stampCm'] or [-1,-1]
    position=f['robotCm'] if f['robotCm'] else [q for boot in f['bootsCm'] for q in boot]
    return dict(stampX=point[0],stampZ=point[1],prints=f['prints'],pose=position)


def counts(row):
    t=row['clock']
    stamps=sum(model.stamp(model.CASES[row['scene']],k) is not None for k in range(t+1))
    return stamps,t+1 if row['scene']==1 else 1


def center(tr,k):
    n=tr['pixels'][k]
    return [round(tr[key][k]/n+.5,3) for key in ('sumX','sumY')] if n else None


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    for k,v in [('cx',1.28),('cz',.96+160/180),('span',3.6),('elevation',36.869898),('seconds',row['clock']/60)]:
        assert isclose(tr[k],v,abs_tol=.0001)
    rig=expected(row)
    assert all(tr['state'][k]==rig[k] for k in ('stampX','stampZ','prints'))
    assert len(tr['state']['pose'])==len(rig['pose'])
    assert all(abs(a-b)<.0001 for a,b in zip(tr['state']['pose'],rig['pose']))
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==35 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    def point(k,xy,lo,hi):
        actual=center(tr,k)
        if not lo<=pix[k]<=hi or not actual or max(abs(a-b) for a,b in zip(actual,xy))>.85:
            fail('Probe misplaced or covered',k,xy,actual,pix[k])
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                            and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    if pix[0] or pix[3]<1400 or pix[2]<4000:
        fail('Uncovered field, parcel or board hidden',pix[:4])
    f=score.frame(row)
    if (tr['draws'],tr['erases'])!=counts(row):
        fail('Skipped physical brush or unintended clear',tr['draws'],tr['erases'])
    # Every texel is checked in the displayed right-hand panel. Bad Y
    # orientation, smoothing or accumulated color errors are all detectable.
    if tr['mask']!=f['mask'] or pix[10:14]!=[n*25 for n in f['histogram']]:
        bad=[j for j,(a,b) in enumerate(zip(tr['mask'],f['mask'])) if a!=b]
        fail('Image does not match the 64 by 48 field',len(tr['mask']),len(bad),bad[:5],pix[10:14])
    for j,(x,z) in enumerate(score.probes(row)):
        point(27+j,(367,226+69*j),268,315)
        if not row['bent'] or j!=2:
            point(31+j,score.project(x,0,z),140,180)
    snow=row['scene']==2
    lengths=score.readings(row)
    if pix[19:22]!=[v*12*(24 if snow else 6) for v in lengths]:
        fail('Sampled height or depth bars',lengths,pix[19:22])
    if snow:
        if row['clock']<=222:
            if min(pix[8:10])<1050:
                fail('Pads not visible')
        elif any(pix[8:10]):
            fail('Pads still cover the final marks')
        if pix[17]<120000 or pix[23]!=256*192 or any(pix[4:8]) or tr['roots']:
            fail('Missing snow sheet or footprint detail')
    else:
        if pix[4]<12000 or pix[6]<3200 or pix[7]<150:
            fail('Lawn, robot or signal missing',pix[4:8])
        if f['short']>=30 and pix[5]<700:
            fail('Stubble hidden')
        x,_,z=f['robotCm']
        point(22,score.project(x,36,z),68,98)
        if row['feed']:
            if pix[24]+pix[25]!=256*192 or tr['roots']:
                fail('Missing monitor')
            point(25,score.monitor(x,z),25,55)
        else:
            roots=[15+int(h==model.SHORT) for h in f['heightsCm']]
            if tr['roots']!=roots or pix[15:17]!=[roots.count(k)*144 for k in (15,16)]:
                fail('Vertex samples differ from root map',tr['roots'].count(16),f['short'])
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],clock=row['clock'],
                generation=tr['generation'],draws=tr['draws'],clears=tr['erases'],
                maskHistogram=[pix[k]//25 for k in range(10,14)],rootReads=len(tr['roots']),
                short=f['short'],prints=f['prints'],cm=lengths,marker=center(tr,22),
                overhead=center(tr,25)),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    generation=0
    last=None
    for tr in trace:
        row=tr['pose']
        if not last or row['scene']!=last['scene'] or row['clock']<last['clock']:
            generation+=1
        if tr['generation']!=generation:
            flags.append([tr['frame'],'History restarted at wrong time'])
        last=row
    for i in (3,4,5,9,10,14,19,21,24,25,26,38,41,45,46,47,48,50,51,54,55,56):
        if image(i,0)==image(i):
            flags.append([i,'Missing change'])
    for i,j in ((22,23),(26,29),(48,53)):
        if at(i)['mask']!=at(j)['mask']:
            flags.append([i,j,'Existing marks changed without a stamp'])
    def count(i):
        return sum(x>0 for x in at(i)['mask'])
    short=[at(i)['roots'].count(16) for i in (19,21,23,29)]
    control=[model.sample(at(i)['mask'],90,58) for i in (12,14,19,21)]
    if short!=[4,20,41,82] or control!=[0,255,0,255]:
        flags.append(['Root transition or persistent path',short,control])
    if count(23)!=501 or count(29)!=1002 or count(53)!=282:
        flags.append('Area changed')
    return dict(generations=generation,shortCounts=short,firstProbe=control,
                lit=[count(i) for i in (23,29,38,41,45,46,47,48,53)],
                snowDepthCm=[at(53)['pixels'][k]/288 for k in (19,20,21)],
                fullMapReadbacks=len(trace),totalRootReads=sum(len(r['roots']) for r in trace))
