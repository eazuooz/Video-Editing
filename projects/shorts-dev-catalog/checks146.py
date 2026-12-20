"""Check GPU readback against the independent integer projection and ordered masks."""
from base64 import b64decode
from math import isclose
from collections import Counter
import score146 as score


def expected(row):
    result=score.expected(row)
    s=score.frame(row)
    assert set(s['ink']).isdisjoint(s['paint'])
    assert len(s['ink'])+len(s['paint'])+result['miss']<=1600
    return result


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i
    assert report_model['fps']==60 and report_model['width']==40
    assert trace['state']==expected(row)
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,90]
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1.e-5)
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=a<=b for a,b in zip(inside,pix))
    cells=b64decode(trace['cells'],validate=True)
    assert len(cells)==1600
    grid=score.grid(row)
    diff=[j for j,(a,b) in enumerate(zip(cells,grid)) if (0 if a in (12,13) else a)!=b]
    flags=[]
    if diff:
        flags.append([i,'Cell centres',len(diff),diff[:10]])
    def area(tag,minimum):
        if (inside[tag]!=pix[tag] or inside[tag]<minimum or (minimum==0 and pix[tag])):
            flags.append([i,'Coverage',tag,inside[tag],pix[tag],minimum])
    for tag in (2,3,4):
        n=grid.count(tag)*256
        if pix[tag]!=n:
            flags.append([i,'Cell area',tag,n,pix[tag]])
        area(tag,n)
    s=score.frame(row)
    for j in range(5):
        area(6+j,500 if j<=len(score.model.passes(s['case'])) else 0)
    area(11,13500)
    area(12,120 if s['markGaps'] else 0)
    area(13,90 if row['focus'] else 0)
    for k,x in ((14,109),(15,266)):
        area(k,2600)
        if abs(trace['left'][k]+trace['right'][k]+1-2*x)>48:
            flags.append([i,'Fixture position',k])
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],state=trace['state'],
                centreCounts={str(k):v for k,v in Counter(cells).items()},
                mismatches=len(diff),visible=inside[1:16]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def last(i):
        return trace[ids[i,60]]
    def cells(i):
        return last(i)['cells']
    if cells(49)!=cells(50) or cells(50)!=cells(52):
        flags.append('Projection reuse changed the print')
    if cells(52)==cells(53) or cells(29)==cells(26):
        flags.append('Missing stamp contrast')
    for i in (3,4,5,19,24,28,38,46,50,53):
        if len({hashes[f'{ids[i,t]:05}.png'] for t in (0,30,60)})<2:
            flags.append([i,'No motion on workbench'])
    measured=dict(uncovered=last(38)['state']['miss'],visibleAfterReverse=last(29)['state']['gold'],
                  projections=[last(i)['state']['built'] for i in (49,50)],
                  stamps=[last(i)['state']['calls'] for i in (52,53)])
    assert measured==dict(uncovered=10,visibleAfterReverse=5,projections=[3,1],stamps=[3,5])
    return measured
