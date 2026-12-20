"""Independently test both editor stamp accumulation and final shader samples."""
from functools import lru_cache
from math import isclose

import score196 as score
import wash196 as model


@lru_cache(None)
def reference():
    return model.report()


def expected(r):
    f=score.frame(r)
    if score.diagram(r):
        return dict(gap=f['gapCm'],applied=0,blue=0,orange=0,floor=0,wall=0,repeatClears=0)
    jet=score.sweep(r)
    over=0
    if r['ops'] and not r['repeat']:
        over=model.frame(model.CASES[r['run']],r['ops'][-8],r['cell'])['overlap']
    return dict(gap=0,blue=f['blue'],orange=f['orange'],wall=f['wallCount'],floor=f['floorCount'],
                applied=len(r['ops'])//8,overlap=over,repeatClears=0,
                jetX=jet[0] if jet else -1,jetSurface=int(jet[1]) if jet else -1)


def center(tr,k):
    n=tr['pixels'][k]
    return [round(tr[name][k]/n+.5,3) for name in ('sumX','sumY')] if n else None


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    for k,v in [('cx',100),('cz',90),('span',270),('elevation',36.869898),('seconds',row['clock']/60)]:
        assert isclose(tr[k],v,abs_tol=.0001)
    s=tr['state']
    for k,v in expected(row).items():
        assert isclose(s[k],v,abs_tol=.0001),(i,k,s[k],v)
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==35 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                              and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    if pix[0] or pix[1]<120000 or pix[2]<23000 or pix[3]<1400:
        fail('Frame or parcel missing',pix[:4])
    f=score.frame(row)
    result=dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'])
    if score.diagram(row):
        axis=score.axis(row,f)
        if tr['mainAxis']!=axis or tr['samples']!=axis or pix[29]!=sum(axis)*4*34 or pix[28]+pix[29]!=804*34:
            fail('Wrong center line or threshold')
        if pix[21]+pix[22]!=800*400 or min(pix[21],pix[22])<20000:
            fail('Missing droplets')
        if sum(pix[23:28])!=800*160 or pix[27]!=800*6:
            fail('Value profile or cutoff missing')
        if row['run']==3 and (min(pix[24:26])<9000 or pix[26]):
            fail('Two individual profiles unavailable')
        if row['run']==4 and (pix[26]<20000 or pix[24]+pix[25]):
            fail('Sum missing')
        return dict(result,gap=s['gap'],drops=2+row['triple'],
                    axisRuns=axis[0]+sum(a<b for a,b in zip(axis,axis[1:])),
                    samples=len(axis),paintPixels=pix[22]),flags
    values=f['floor']+f['wall']
    n=len(values)
    if (len(s['cells'])!=1600 or [v&3 for v in s['cells'][:n]]!=values
            or any(s['cells'][n:]) or tr['samples']!=values):
        fail('Editor map or GPU texel mismatch',n,len(tr['samples']))
    overlap=row['view']==12 and row['clock']>=90
    if s['cells'].count(5)!=(8 if overlap else 0) or bool(pix[20])!=overlap:
        fail('Wrong overlap highlight')
    jet=score.sweep(row)
    if jet:
        x,wall=jet
        pt=center(tr,14)
        if (not pt or abs(pt[0]-(140+4*x))>.5 or abs(pt[1]-(356 if wall else 636))>.5 or
                not 26<=pix[14]/(320 if wall else 240)<=32 or pix[17]<1700):
            fail('Nozzle or stream moved',pt,jet,pix[14])
    elif pix[14]+pix[17]:
        fail('Water persists after the sweep')
    # A stream covers only blank cells. A gold rim stays on the second stamp.
    for wall,surface in enumerate(('floor','wall')):
        tag=7 if wall else 4
        area=(3.2 if wall else 2.4)*4*row['cell']**2
        areas=[f[surface].count(k)*area for k in range(3)]
        seen=pix[tag:tag+3]
        if jet and bool(wall)==jet[1]:
            seen[0]+=pix[14]
        if not wall:
            seen[1]+=pix[20]
        if any(abs(a-b)>.1 for a,b in zip(areas,seen)):
            fail('Surface coverage pixels',surface,areas,seen)
    cells=n//2 if row['view']<=5 else n
    bars=[f[k]*800*46/cells for k in ('blue','orange')]
    if any(abs(a-b)>.1 for a,b in zip(bars,pix[15:17])):
        fail('Incorrect fraction bars',bars,pix[15:17])
    return dict(result,painted=f['marked'],total=cells,percent=100*f['marked']/cells,
                sampleCount=n,repeat=row['repeat'],jet=center(tr,14),blue=f['blue'],
                orange=f['orange'],overlap=s['overlap']),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for i in (4,8,9,10,12,14,16,19,22,24,28,29,33,35,36,39,42,45,48,49,50,51,52,53,54,55,56):
        if image(i,0)==image(i,60):
            flags.append([i,'Missing change'])
    def n(i):
        return sum(bool(k) for k in at(i)['samples'])
    counts=[n(i) for i in (10,13,33,35,38,41,44,46,49,50,53,55,56)]
    if counts!=[75,32,32,32,56,56,88,312,72,56,56,28,0]:
        flags.append(['Changed stain count',counts])
    if at(33)['samples']!=at(35)['samples'] or at(35)['state']['overlap']!=32:
        flags.append('Duplicate stamp changed the map')
    repeat=[r for r in trace if r['pose']['view']==17]
    if (any(r['samples']!=at(50)['samples'] or r['state']['repeatClears'] for r in repeat)
            or at(53)['state']['applied']-at(50)['state']['applied']!=20):
        flags.append('Second sweep must reuse the clean wall')
    def runs(i):
        a=at(i)['samples']
        return a[0]+sum(x<y for x,y in zip(a,a[1:]))
    parts=[runs(i) for i in (20,26,28,29)]
    if parts!=[2,1,1,3] or at(26)['pixels'][22]<=at(20)['pixels'][22]:
        flags.append(['Wrong contour change',parts])
    return dict(paintedCounts=counts,axisRuns=parts,repeatedWallSamples=len(repeat),
                areaSamples=sum(len(r['samples']) for r in trace if r['pose']['run']<3),
                profileSamples=sum(len(r['samples']) for r in trace if r['pose']['run']>=3))
