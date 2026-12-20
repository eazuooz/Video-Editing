"""Compare the tabletop trace with the archived CPU experiment and its guides."""
from math import cos, sin, radians, hypot, isfinite
import mosaic131 as m
import score131 as score


def validate_pose(p):
    assert p==score.pose(p['id'],p['tick'])
    assert all(type(v)==int for v in p.values() if not isinstance(v,list))
    for key in ('cells','second'):
        assert all(type(b)==int and b>=0 and b & ~score.FULL==0 for b in p[key])
    assert len(p['cells'])==p['w']*p['h']
    assert len(p['second'])==(24 if p['view']==15 else 0)
    assert -1<=p['focus']<len(p['cells'])
    assert all(type(i)==int and 0<=i<len(p['cells']) for i in p['hot'])
    assert p['cells'].count(0)==int(p['id']==30 and p['tick']>=18)
    assert not (p['walk']>=0 and p['scan'])
    assert 0<=p['turn']<=90 and 0<=p['gap']<=600
    if 4<=p['view']<=7:
        assert p['cells'][p['focus']]!=0
    if p['view']==6:
        assert p['focus'] in (0,6)
        bit=m.S if p['focus']==0 else m.N
        assert p['cells'][p['focus']]==score.domain(t for t in m.TILES if not t&bit)


def inspect(p,domains):
    if not domains or p['view']==3 or 0<p['turn']<90 or p['gap']:
        return 0,[]
    tiles = list(map(score.tile,domains))
    seams,bad = 0,[]
    for i,t in enumerate(tiles):
        for d,j in m.neighbours(p['w'],p['h'],i):
            if i>=j or min(t,tiles[j])<0:
                continue
            seams+=1
            if not m.matches(t,d,tiles[j]):
                bad.extend((i,j))
    return seams,bad


def expected(p,model):
    w,v,focus = p['w'],p['view'],p['focus']
    settled = sum(b.bit_count()==1 for b in p['cells'])
    live = p['cells'][focus].bit_count() if focus>=0 else 0
    lit = p['clock'] if v==3 else live if 4<=v<=7 else 0
    seams,broken = inspect(p,p['cells'])
    _,other = inspect(p,p['second'])
    reached,route = [],[]
    if w==6 and settled==24:
        cells = list(map(score.tile,p['cells']))
        board = next(b for b in (model['generated'],*map(model['gates'].get,('split','joined')))
                     if cells==b['tiles'])
        reached = board['reachable']
        # An approach to a wall is recorded separately from reaching the exit.
        route = board['route'] or m.inspect(w,4,cells,6,8)['route']
        assert seams==board['seams']==38 and not broken
    assert p['scan']<=seams and not (p['walk']>=0 and p['walk']>(len(route)-1)*60)
    assert not (p['scan'] and broken and v!=1)
    return dict(pots=2,drawn=w*p['h']+len(p['second'])+12*int(4<=v<=7),
                settled=settled,live=live,lit=lit,dots=p['scan']-int(bool(p['scan'] and broken)),
                seams=seams,broken=broken,otherBroken=other,reached=reached,route=route,
                elevation={2:54,3:67,4:69,6:69,8:65}[w])


def cart(p,route):
    if p['walk']<0:
        return (-1,-1)
    k=min(p['walk']//60,len(route)-2)
    f=p['walk']/60-k
    a,b=route[k:k+2]
    x=(a%6)*(1-f)+(b%6)*f
    y=(a//6)*(1-f)+(b//6)*f
    return (540+141*(x-2.5),542+141*((y-1.5)*sin(radians(69))-.091*cos(radians(69))))


def visible(p,exp):
    # Require actual pixel coverage after occlusion, not just draw counts.
    checks={5:150}
    if p['hot']:
        checks[6]=260
    if exp['lit']:
        checks[7]=600*exp['lit']
    if 3<=p['view']<=7 and exp['lit']<12:
        checks[8]=500*(12-exp['lit'])
    if exp['dots']:
        checks[9]=90*exp['dots']
    if ((exp['broken'] and p['id'] not in (3,43,44)) or 0 in p['cells']):
        checks[10]=180
    if p['walk']>=0:
        checks.update({11:500,12:500*len(exp['reached'])})
        if p['walk']>=60:
            checks[13]=200
    if p['view'] in (10,11) or p['w']==6:
        checks[15]=160
    if p['view']==2:
        checks[4]=700
    if p['view']==1:
        checks[2]=7000
    return checks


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
        if (safe[9]>0)!=bool(exp['dots']) or (safe[11]>0)!=(row['walk']>=0):
            issues.append([i,'Unexpected cart or dots'])
    cx,cy=trace['cart']['x'],trace['cart']['y']
    ax,ay=cart(row,exp['route'])
    if not (isfinite(cx) and isfinite(cy) and hypot(cx-ax,cy-ay)<.04):
        issues.append([i,'Cart projection',cx,cy,ax,ay])
    return dict(id=row['id'],tick=row['tick'],bounds=bounds,cart=[cx,cy],
                arrived=bool(exp['route'] and exp['route'][-1]==11 and
                             row['walk']==(len(exp['route'])-1)*60),
                **exp),issues


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        flags.append(['Readback sign changed between samples'])
    stages = {
        'rotate':[(5,0),(5,30),(5,60)],
        'shapeFamilies':[(i,60) for i in (8,9,10,11)],
        'centerChoices':[(i,60) for i in (13,16,19,20)],
        'oppositeEdges':[(17,60),(18,60)],
        'generator':[(i,60) for i in (21,22,23)],
        'boundary':[(26,60),(27,60),(29,60),(30,60),(31,60),(33,60)],
        'seams':[(35,0),(35,30),(35,60)],
        'wall':[(37,0),(37,60)],
        'join':[(40,0),(40,60)],
        'across':[(42,0),(42,30),(42,60)],
        'position':[(43,60),(44,60),(45,60)],
        'chain':[(47,60),(48,30),(48,60)],
        'garden':[(51,0),(51,30),(51,60),(52,60)],
        'reprise':[(53,60),(54,60)]}
    out={}
    for label,poses in stages.items():
        frames=[ids[key] for key in poses]
        if len({hashes[f'{i:05}.png'] for i in frames})!=len(frames):
            flags.append(['Repeated evidence',label,frames])
        out[label]=frames
    for label,key,values in (('shapeFamilies','lit',[3,7,11,12]),
                             ('centerChoices','lit',[12,7,3,1]),('oppositeEdges','lit',[5,5])):
        if [trace[i][key] for i in out[label]]!=values:
            flags.append(['Wrong count',label,values])
    for a,b in ((23,50),(36,38),(41,42),(42,54)):
        if trace[ids[a,60]]['pose']['cells']!=trace[ids[b,60]]['pose']['cells']:
            flags.append(['Changed board between checks',a,b])
    return out
