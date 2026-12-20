"""Check independent engine geometry, route and contact observations against blocks135."""
from math import sin,cos,radians,hypot
import blocks135 as m
import score135 as score


def validate_pose(p):
    assert p==score.pose(p['id'],p['tick'])
    assert all(type(q)==int for v in p.values() for q in (v if isinstance(v,list) else [v]))
    assert all(len(p[k])==49 for k in ('cells','collision','lamp','mini','nav'))
    assert bool(p['other'])==(6<=p['view']<=8)
    assert p['lift']==sorted(p['lift']) and len(p['lift'])==6
    assert all(0<=q<=4200 for q in p['lift'])


def crop(v):
    if v==1:
        return 0,0,7,7
    if v in (2,3):
        return 1,2,3,2
    if 6<=v<=9:
        return 1,1,3,4
    return 1,2,5,2


def client(p,reverse):
    order=range(48,-1,-1) if reverse else range(49)
    tiles=m.inlays(p['cells'],order)
    arr=[0]*49
    for j,i in enumerate(tiles):
        if j>=p['pins']:
            break
        arr[i]=tiles[i]
    return arr


def expected(p,model):
    v=p['view']
    r=score.state(m.CASES[p['trial']],p['clock'])
    assert p['cells']==r['cells'] and p['mini']==r['mini']
    assert [m.solid(x) for x in p['collision']]==r['solid']
    assert m.transect(p['lamp'])==r['ray'] and m.route(p['nav'])==r['route']
    assert 0<=p['steps']<=max(0,len(r['route'])-1)
    assert model['gate']==m.GATE and model['layers']==list(r['layers'])
    pair=bool(p['other'])
    first=second=errors=faces=stripes=0
    if v!=10 and p['face']:
        x0,z0,w,h=crop(v)
        for g in (p['other'],p['cells']) if pair else (p['cells'],):
            for z in range(z0+1,z0+h):
                if pair and not p['reveal'] and z==2:
                    continue
                for x in range(x0,x0+w):
                    dest=z*7+x
                    if m.front(g,dest):
                        faces+=1
                        if p['look']:
                            stripes+=m.front(g,dest,p['look'])
    if pair and p['look']:
        first,second=[m.front(g,m.FOCUS,p['look']) for g in (p['other'],p['cells'])]
        if p['judge']:
            errors=int(first!=model['thin']['twoRows'])+int(second!=model['backed']['twoRows'])
    occupied=[sum(q!=0 for q in a) for a in r['layers'].values()]
    return dict(boats=int(v==1 or v in (4,5) or v>=11),beamEnd=r['ray']['endX'],
                hull3=round(3*r['boatX']),contact=r['contact'] if r['contact'] is not None else -1,
                gate=r['gate'],miniGate=r['mini'][m.GATE],mask=m.connections(p['cells'],16),
                faces=faces,stripes=stripes,first=first,second=second,errors=errors,
                arrival=int(r['arrived']),projectedSteps=p['steps'],outputCount=p['outputs'],
                route=r['route'],lit=r['ray']['lit'],occupied=occupied,
                forward=client(p,False),reverse=client(p,True))


def projections(p,exp):
    v=p['view']
    absent=(-1.,-1.)
    if 6<=v<=10:
        return dict(beam=absent,vessel=absent,stop=absent)
    a=radians(18 if v in (2,3) else 45)
    if v==1:
        cx,cy,scale,mx,mz=272,536,6.2,35,35
    elif v<=3:
        cx,cy,scale,mx,mz=272,750,12.3,25,30
    else:
        cx,cy,scale,mx,mz=540,390,17.5,35,30
    def project(x,h):
        return cx+(x-mx)*scale,cy+scale*((35-mz)*sin(a)-h*cos(a))
    return dict(vessel=project(exp['hull3']/3,.25) if exp['boats'] else absent,
                beam=project(exp['beamEnd'],.18+p['lift'][5]/100) if p['showBeam'] else absent,
                stop=project(30,0))


def visible(p,exp):
    """Minimum actual visible fragments after depth testing and readback."""
    v=p['view']
    need={}
    if v!=10:
        need.update({1:1500,2:1000})
    if exp['boats']:
        need[4]=100 if v==1 else 550
    if v<=3 or v>=10 and v<=16 and p['showMap'] or v in (4,5,9,17):
        need[11]=1800
    if v in (4,5,17) and p['face'] or 6<=v<=8 or 11<=v<=16:
        need[5]=450
    if 6<=v<=8:
        need[9]=450
        if p['look']:
            need[6]=250*(exp['first']+exp['second'])
        if p['judge']:
            need[14]=270
            if exp['errors']:
                need[13]=270
    if v==10 and p['pins']:
        need[7]=45*p['pins']
    if v in (2,3) and p['clock']==120:
        need.update({3:120,5:200,6:100,7:100,8:250})
    if 11<=v<=16:
        need[10]=200
        if p['showBeam']:
            need[8]=150
        if exp['route']:
            need[12]=130
        if p['showEdge'] and p['trial']==2:
            need[13]=150
    return need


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
        if (safe[4]>0)!=bool(exp['boats']) or (not row['face'] and safe[5]+safe[6]):
            issues.append([i,'Unexpected boat or wall front'])
    for k,(a,b) in projections(row,exp).items():
        if not hypot(trace[k]['x']-a,trace[k]['y']-b)<.04:
            issues.append([i,'Position',k,trace[k],[a,b]])
    return dict(id=row['id'],tick=row['tick'],bounds=bounds,vessel=trace['vessel'],
                stop=trace['stop'],beam=trace['beam'],**exp),issues


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Readback sign changed'])
    groups={
        'digits':[(3,60),(4,60),(5,60)],
        'split':[(6,60),(7,60),(8,60),(10,60)],
        'height':[(12,60),(14,60)],
        'water':[(15,60),(16,30),(16,60)],
        'backing':[(20,60),(21,60),(24,60),(25,60)],
        'oneStone':[(27,60),(28,60),(29,60)],
        'pins':[(30,0),(30,60),(31,60),(32,60)],
        'beam':[(34,60),(35,60),(36,60),(37,60),(39,60)],
        'stale':[(40,0),(40,60),(42,60),(43,60),(44,60),(45,60)],
        'fixed':[(47,49),(47,50),(48,36),(48,60),(49,60),(50,60),(51,60)],
        'sameEdge':[(43,60),(48,36)]}
    out={}
    for label,keys in groups.items():
        frames=[ids[k] for k in keys]
        if len({hashes[f'{j:05}.png'] for j in frames})!=len(frames):
            flags.append(['Repeated evidence',label,frames])
        out[label]=frames
    def sample(i,t=60):
        return trace[ids[i,t]]
    if sample(32)['forward']!=sample(32)['reverse']:
        flags.append(['Decoration depends on iteration order'])
    if [sample(i)['errors'] for i in (24,25)]!=[1,0]:
        flags.append(['Incorrect bands'])
    if [sample(i)['beamEnd'] for i in (36,37)]!=[55,30]:
        flags.append(['Wrong beam reach'])
    if [sample(i,t)['contact'] for i,t in ((43,60),(48,36))]!=[24,-1]:
        flags.append(['Unexpected collision'])
    if sample(43)['hull3']!=sample(48,36)['hull3'] or sample(50)['arrival']!=1:
        flags.append(['Different attempt or missing arrival'])
    return out
