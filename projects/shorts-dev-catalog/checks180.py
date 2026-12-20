"""Check the unlit card path, direct terms and source visibility independently."""
import math
import re
import gloss180 as model

import score180 as score


def compare(actual,want,field='reading'):
    if isinstance(want,list):
        assert type(actual)==list and len(actual)==len(want),field
        for a,b in zip(actual,want):
            compare(a,b,field)
    elif isinstance(want,dict):
        assert type(actual)==dict and actual.keys()==want.keys(),field
        for k,v in want.items():
            compare(actual[k],v,k)
    elif type(want)==float:
        assert type(actual) in (float,int) and math.isclose(actual,want,abs_tol=.0002),(field,actual,want)
    else:
        assert type(want)==type(actual) and want==actual,(field,actual,want)


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Different reflection bench')
    return [score.state(row,j) for j in range(2)]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    for j,r in enumerate(expected(row,score.MODEL)):
        base=score.BASE[j]
        def fit(x,y,margin):
            assert 271+margin<x<1052-margin and abs(y-base)+margin<185,(row,x,y)
        fit(score.CX,base-10.5,score.RADIUS)
        for dx,dy in score.positions(r):
            assert math.hypot(dx,dy)<score.RADIUS
        if r['name'] in model.MIRROR:
            panel=model.card(r['card'][0],r['yaw'])
            for u in (-1.4,1.4):
                for h in (-1.1,1.1):
                    p=[c+u*a+h*b for c,a,b in zip(r['card'],panel['right'],panel['up'])]
                    assert p[1]>1 and p[2]<-1
                    x,y=score.project(p,base)
                    fit(x,y,6)
                    assert x>score.CX+score.RADIUS+10
            hit=model.probe(r['name'],r['t'],*r['image'])['intersection']
            assert hit['hit'] and math.dist(hit['point'],r['sampled'])<1e-8
            if r['phase']:
                for point in ([0.,.5,-6.],r['point'],r['target']):
                    fit(*score.project(point,base),18)
        else:
            assert math.dist(model.reflect([0,0,1],r['spot']),r['light'])<1e-8
            if row['view'] not in (8,9,10):
                p=[c+1.95*d for c,d in zip(r['spot'],r['light'])]
                fit(842+48*p[0],base-52-48*p[2],25)
                fit(842+48*r['spot'][0],base-52+48*3.42,20)


def _channels(c):
    assert type(c)==int and 0<=c<=0xffffff
    return [c>>16,(c>>8)&255,c&255]


def targets(row,r):
    for x,y in score.positions(r):
        probe=score.sample(r,x,y)
        red=bool(probe['intersection'] and probe['intersection']['hit'])
        yield 4+red,score.display(probe['rgb'])
    if r['name'] in model.MIRROR:
        yield 7,[234,53,37]
    elif row['view']==8:
        yield 8,[255,192,70]
    elif row['view'] in (9,10):
        yield 7,[round(c*255/max(r['response'])) for c in r['response']]
    else:
        yield 7,[255,249,231]


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==2
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    assert len(trace['sphere'])==2 and all(re.fullmatch('[0-9a-f]{64}',h) for h in trace['sphere'])
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert len(trace['probeTags'])==len(trace['probeRgb'])==24
    flags=[]
    panels=[]
    v=row['view']
    for j,r in enumerate(trace['state']):
        start=1+20*j
        base=score.BASE[j]
        mirror=r['name'] in model.MIRROR
        def need(part,minimum):
            tag=start+part
            if clear[tag]<minimum:
                flags.append([i,j,'Missing surface',part,clear[tag],minimum])
        for part in range(1,13):
            tag=start+part
            if not pixels[tag]:
                continue
            l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
            if not (clear[tag]==pixels[tag] and 280<l<=h<1051 and
                    base-185<=t<=b<=base+185 and pixels[tag]<=(h-l+1)*(b-t+1)):
                flags.append([i,j,'Clipped or obscured',part,l,h,t,b])
        for part,minimum in ((1,50000),(2,1200),(3,800),(4,45000),(6,500),(7,500)):
            need(part,minimum)
        if abs(pixels[start+4]+pixels[start+5]-math.pi*score.RADIUS**2)>60:
            flags.append([i,j,'Wrong projected area'])
        if mirror:
            need(5,180)
            if v>=15 and j:
                need(11,250)
                if r['phase']>=.5:
                    need(8,100)
                if r['phase']>=1.5:
                    need(9,100)
                if r['phase']==2:
                    need(12,240)
                    x,y=score.project(r['target'],base)
                    m=start+12
                    if abs(trace['left'][m]+trace['right'][m]+1-2*x)>2 or abs(
                            trace['top'][m]+trace['bottom'][m]+1-2*y)>2:
                        flags.append([i,j,'Ray endpoint moved',x,y])
        elif pixels[start+5]:
            flags.append([i,j,'Unexpected card on direct-light ball'])
        elif v==8:
            need(8,160)
            width=trace['right'][start+8]+1-trace['left'][start+8]
            if abs(width-4-score.RADIUS*r['width'])>1.1:
                flags.append([i,j,'Wrong half-height bracket',width])
        elif v not in (9,10):
            need(10,120)
            need(11,420)
            if v!=6 or r['phase']>=.5:
                need(8,120)
            if v==6 and r['phase']>=1.5:
                need(9,100)
        errors=[]
        for m,(part,channels) in enumerate(targets(row,r)):
            offset=12*j+m
            got=_channels(trace['probeRgb'][offset])
            error=max(abs(a-b) for a,b in zip(channels,got))
            errors.append(error)
            if error>2 or trace['probeTags'][offset]!=start+part:
                flags.append([i,j,'Optical probe mismatch',m,got,channels,
                              trace['probeTags'][offset],start+part])
        panels.append(dict(name=r['name'],t=r['t'],image=r['image'],hit=r['hit'],angle=r['angle'],
                           width=r['width'],redPixels=pixels[start+5],maxChannelError=max(errors)))
    return dict(frame=i,id=row['id'],view=v,tick=row['tick'],clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def at(i,t=60):
        return trace[ids[i,t]]
    def sweep(v):
        return {r['pose']['clock']:r for r in trace if r['pose']['view']==v}
    def image(i):
        return hashes[f'{ids[i,60]:05}.png']
    for i in (7,10,13,17,23,26,29,32,35,41,44,50):
        r=at(i)
        if r['sphere'][0]==r['sphere'][1]:
            flags.append([i,'Missing sphere comparison'])
    for a,b in ((7,8),(10,11),(22,23),(25,26),(29,32),(49,50)):
        if image(a)!=image(b):
            flags.append([a,b,'Setup drift'])
    for a,b in ((15,16),(16,17),(18,19),(19,20),(34,35),(40,41),
                (42,43),(43,44),(45,46),(46,47),(47,48),(48,49),(51,53)):
        if image(a)==image(b):
            flags.append([a,b,'Missing movement'])
    assert [at(i)['state'][1]['angle'] for i in (15,16,17)]==score.MODEL['angles']
    compare([at(i)['state'][1]['spot'][0] for i in (15,16,17)],score.MODEL['phongX'])
    for s in at(26)['state']:
        compare(s['width'],score.MODEL['lobes'][s['name']]['width'])
    turns=sweep(13)
    assert [turns[k]['state'][1]['hit'] for k in (0,60,120)]==score.MODEL['turnHit']
    run=sweep(14)
    assert sorted(run)==list(range(121))
    assert [i for i in sorted(run) if run[i]['state'][1]['hit']]==list(range(30,91))
    assert [i for i in sorted(run) if run[i]['probeTags'][13]==26]==list(range(30,91))
    moves=[r for r in trace if r['pose']['view']==14]
    if len({r['sphere'][0] for r in moves})!=1:
        flags.append(['Fixed reflection changed'])
    if any(r['sphere'][1]!=run[r['pose']['clock']]['sphere'][1] for r in moves):
        flags.append(['Inconsistent reflection at repeated tick'])
    if len({r['sphere'][1] for r in run.values()})!=121:
        flags.append(['Repeating live reflection'])
    assert run[0]['sphere'][0]==run[0]['sphere'][1]
    compare([run[t]['state'][1]['image'] for t in (0,60,120)],score.MODEL['tracedXY'])
    assert at(51)['state'][1]['hit'] and not at(52,2)['state'][1]['hit']
    compare(at(50)['state'][1]['target'],score.MODEL['redAt'])
    return dict(movingTicks=121,firstRed=30,lastRed=90,redSamples=61,
                tracedXY=score.MODEL['tracedXY'],direct=score.MODEL['lobes'],
                measuredBeforeDisplay=True,mirrorBounces=1)
