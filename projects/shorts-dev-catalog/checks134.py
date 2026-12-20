"""Cross-check the pin, magnifier and all 100 ledger cells against the dry run."""
from math import cos,hypot,radians,sin
import dots134 as m
import score134 as score


def validate_pose(p):
    assert p==score.pose(p['id'],p['tick'])
    assert all(type(x)==int for k,v in p.items() if k!='caseName'
               for x in (v if isinstance(v,list) else [v]))
    assert len(p['counts'])==5 and all(0<=n<=20 for n in p['counts'])
    n=sum(p['counts'])
    assert all(len(p[k])==n for k in ('xs','zs','centersX','centersZ'))
    assert all(abs(x)<=70000 for k in ('xs','zs') for x in p[k])
    assert p['ring'] in (1200,6000) and p['reach']==int(24<=p['id']<=27)
    assert (p['stamp']>0)==(p['y']==0)
    if p['stamp']:
        assert p['stamp']==p['counts'][p['sheet']]
        assert (p['x'],p['z'])==(p['centersX'][-1],p['centersZ'][-1])


def expected(p,model):
    case=p['caseName']
    small=p['ring']==1200
    cells=[]
    inside=enlarged=segments=0
    k=0
    # Read independent model classifications in sheet order. Only the first
    # mark from each of two sheets is printed in the bookend comparison.
    for sheet,n in enumerate(p['counts']):
        if n:
            marks=score.page(case,sheet)
            prev=(0,0)
            for d in marks[:n]:
                ok=d['small' if small else 'large']
                cells.append(10 if ok else 11)
                inside+=ok
                x,z=p['xs'][k],p['zs'][k]
                center=(p['centersX'][k],p['centersZ'][k])
                assert (x,z)==(round(d['x']*1000),round(d['z']*1000))
                assert center==tuple(round(v*1000) for v in d['center'])
                segments+=int(bool(p['path']) and center!=prev)
                prev=center
                sx,sy=p['origin']*1000+x*p['scale'],715000-z*p['scale']
                enlarged+=63000<=sx<=607000 and 535000<=sy<=895000
                k+=1
        cells.extend([12]*(20-n))
    assert enlarged==k==sum(p['counts'])
    if k==100:
        assert inside==model['cases'][case]['small' if small else 'large']
    assert inside==sum(score.hits(p))
    sx,sy=p['origin']*1000+p['x']*p['scale'],715000-p['z']*p['scale']
    assert not p['cross'] or (90000<=sx<=580000 and 563000<=sy<=867000)
    return dict(bottles=1,printed=p['counts'][p['sheet']],inside=inside,cells=cells,
                enlarged=enlarged,traceSegments=segments,
                tipVisible=int(90000<=sx<=580000 and 563000<=sy<=867000))


def projections(p):
    a=radians(17.5)
    return dict(pin=(540+p['x']*.006,359-.006*(p['z']*sin(a)+p['y']*cos(a))),
                detail=(p['origin']+.001*p['x']*p['scale'],715-.001*p['z']*p['scale']))


def visible(p,exp):
    # Compare visible fragments, including both kinds of counted squares and
    # the corners of ink marks even when several have the same coordinates.
    minimum={1:3000,2:30000,3:1000,4:80,6:50000}
    for tag,area in ((10,600),(11,500),(12,425)):
        if tag in exp['cells']:
            minimum[tag]=exp['cells'].count(tag)*area
    if exp['enlarged']:
        minimum[8]=24
    if p['ring']==1200:
        minimum[14]=90
    elif p['scale']<=27:
        minimum[7]=80
    if exp['tipVisible'] and p['cross']:
        minimum[9]=200
    if p['reach']:
        minimum[13]=800
    if p['correction'] and hypot(p['x']-p['rawX'],p['z']-p['rawZ'])>8000:
        minimum[15]=30
    return minimum


def assess(row,i,trace,report_model):
    validate_pose(row)
    exp=expected(row,report_model)
    issues=[]
    for k,val in dict(frame=i,pose=row,**exp).items():
        if trace.get(k)!=val:
            issues.append([i,'Mismatch',k,trace.get(k),val])
    if trace.get('orientation') not in (-1,1):
        issues.append([i,'Uncalibrated readback'])
    bounds=[trace[k] for k in ('minX','minY','maxX','maxY')]
    x,y,r,b=bounds
    if not (28<=x<r<1052 and 150<=y<b<930):
        issues.append([i,'Guide covers geometry',bounds])
    pixels,safe=trace['pixels'],trace['safe']
    if (len(pixels)!=16 or len(safe)!=16 or sum(pixels)!=1080**2 or sum(safe)!=1024*780
            or any(type(n)!=int or n<0 for n in pixels+safe) or pixels[1:]!=safe[1:]):
        issues.append([i,'Invalid surface masks'])
    else:
        for tag,count in visible(row,exp).items():
            if safe[tag]<count:
                issues.append([i,'Missing foreground',tag,safe[tag],count])
        for tag,allowed in ((13,row['reach']),(14,row['ring']==1200),(15,row['correction']),
                            (8,sum(row['counts']))):
            if safe[tag] and not allowed:
                issues.append([i,'Unexpected ink or guide',tag,safe[tag]])
    for k,(a,b) in projections(row).items():
        if not hypot(trace[k]['x']-a,trace[k]['y']-b)<.04:
            issues.append([i,'Position',k,trace[k],[a,b]])
    return dict(id=row['id'],tick=row['tick'],bounds=bounds,pin=trace['pin'],
                detail=trace['detail'],case=row['caseName'],total=sum(row['counts']),
                radius=row['ring']/1000,**exp),issues


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append(['Readback sign changed'])
    groups={
        'opening':[(3,0),(4,60),(5,60)],
        'drift':[(6,60),(7,30),(8,60),(10,60)],
        'directions':[(12,60),(13,60),(14,60)],
        'learned':[(17,60),(18,30),(19,60),(20,60)],
        'reach':[(24,60),(25,60),(26,30),(26,60)],
        'returnAmount':[(30,60),(33,60),(36,60)],
        'size':[(36,60),(37,60),(39,60)],
        'spread':[(39,60),(41,60)],
        'short':[(44,60),(45,60),(46,60)],
        'full':[(47,60),(48,60),(49,60)],
        'pauseTotals':[(50,60),(52,60)]}
    out={}
    for name,keys in groups.items():
        frames=[ids[k] for k in keys]
        if len(set(hashes[f'{j:05}.png'] for j in frames))!=len(frames):
            flags.append(['Repeated evidence',name,frames])
        out[name]=frames
    for i,n in ((12,20),(14,17),(17,100),(19,31),(20,100),(30,20),(33,74),
                (36,100),(37,36),(39,36),(41,100),(42,36),(50,24),(52,95)):
        if trace[ids[i,60]]['inside']!=n:
            flags.append(['Count at line',i,n])
    for a,b in ((4,53),(5,55),(44,47),(36,37),(37,39),(39,42)):
        first,second=[trace[ids[j,60]]['pose'] for j in (a,b)]
        if any(first[k]!=second[k] for k in ('xs','zs','centersX','centersZ','counts')):
            flags.append(['Changed marks',a,b])
    return out
