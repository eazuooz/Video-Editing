"""Independent integer state and depth-tested mask checks for the 138 pilot."""
from math import cos,sin,radians,isclose
import atlas138 as m
import guide138 as guide
import score138 as score


def project(row,x,y,z):
    cx,cz,width,elev=score.camera(row['view'])
    a=radians(elev)
    return 540+(x-cx)*1080/width,540-((z-cz)*sin(a)+y*cos(a))*1080/width


def validate_pose(row):
    assert row==score.pose(row['id'],row['tick'])
    w=score.WORLD
    owner=w['warped']['owner']
    assert row['seed']==m.SEED and len(row['places'])==4 and len(row['zones'])==5
    for kind in ('gates','roads','trees'):
        pairs=row[kind]
        assert len(pairs)%2==0
        for a,b in zip(pairs[::2],pairs[1::2]):
            assert (owner[a]!=owner[b])==(kind=='gates')
            if kind!='trees':
                assert m.d2(a,b)==1
    for key in ('ghost','active'):
        path=row[key]
        if path:
            assert path[0]==score.ORIGIN and all(owner[c]==0 for c in path)
            m.price(path,w['levels'])
    for cell in (114,200):
        x,z=m.coord(cell)
        for side in (-1,1):
            px,py=project(row,x+.405*side,.3*w['levels'][cell]+.285*(1+side),z+.35*side)
            assert 28<px<1052 and 150<py<930,(px,py)
    for _,x,y in guide.badges(row):
        assert 55<x<1025 and 182<y<898


def expected(row,report_model):
    assert report_model==score.MODEL
    v,k=row['view'],row['clock']
    w=score.REPLAY if v==17 else score.WORLD
    r=score.snapshot(v,k)
    attempt=r['attempt']
    owners=r['owner'] or [-1]*m.COUNT
    edges={tuple(sorted(pair)) for pair in r['gates']}
    for path in r['roads']:
        edges.update(tuple(sorted(pair)) for pair in score.pairs(path))
    return dict(sites=w['sites'],phase=w['phase'],owner=owners,planned=[a['site'] for a in w['places']],
                attempt=attempt['cell'] if attempt else -1,
                distance2=attempt['distance2'] if attempt and attempt['nearest']>=0 else -1,
                prior=attempt['nearest'] if attempt else -1,accept=int(attempt['accepted']) if attempt else -1,
                visible=len(r['sites']),changed=sum(o>=0 and o!=d for o,d in zip(owners,w['straight']['owner'])),
                borders=len(r['borders']),queryX=m.query(score.ORIGIN,w['phase'],row['bend'])[0],
                assigned=sum(o>=0 for o in owners),ties=len(r['ties']),
                legal=sum(1<<j for j in w['places'][1]['candidates']),
                steps=r['preview']['steps'] if r['preview'] else 0,
                cost=r['preview']['cost'] if r['preview'] else 0,
                edges=len(edges),total=sum(m.price(e,w['levels']) for e in edges),
                reached=score.reached(r,row['spread'] if row['spread']>=0 else None) if r['places'] else 0,
                links=len(r['trees']),crossings=len(r['gates']),habitats=sum(x>=0 for x in row['zones']))


def match(actual,want):
    assert actual.keys()==want.keys()
    for k,req in want.items():
        val=actual[k]
        if isinstance(req,list):
            assert isinstance(val,list) and len(val)==len(req),k
            assert all(type(u)==int and u==v for u,v in zip(val,req)),k
        else:
            assert type(val)==int and val==req,(k,val,req)


def assess(row,i,trace,report_model):
    validate_pose(row)
    match(trace['pose'],row)
    want=expected(row,report_model)
    match(trace['state'],want)
    assert trace['orientation'] in (-1,1) and trace['frame']==i and trace['stones']==2
    assert all(isclose(trace[k],val,abs_tol=.00001) for k,val in
               zip(('cx','cz','span','elevation'),score.camera(row['view'])))
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    pix,safe=trace['pixels'],trace['safe']
    assert all(len(trace[k])==48 for k in ('left','top','right','bottom','pixels','safe'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    v=row['view']
    zoom=v in (4,5,13,14,15)
    ruler=v in (4,5)
    walk=v in (13,14,15)
    flags=[]
    def need(tag,minimum,shown=True,contained=True):
        if shown:
            if safe[tag]<minimum or (contained and pix[tag]!=safe[tag]):
                flags.append([i,'Visibility',tag,safe[tag],pix[tag],minimum])
        elif pix[tag]:
            flags.append([i,'Unexpected mark',tag,pix[tag]])
    def position(tag,x,y,dx=6,dy=8):
        a=(trace['left'][tag]+trace['right'][tag]+1)/2
        b=(trace['top'][tag]+trace['bottom'][tag]+1)/2
        if abs(x-a)>dx or abs(y-b)>dy:
            flags.append([i,'Position',tag,a,b,round(x,1),round(y,1)])
    need(2,360)
    need(3,100,want['borders']>0,not zoom)
    # Each visible badge is identified independently before the letters are added.
    markers={j:(x,y) for j,x,y in guide.badges(row)}
    for j in range(5):
        need(4+j,1150,j in markers)
        if j in markers:
            position(4+j,*markers[j])
        need(31+j,1150,bool(row['candidates']&(1<<j)))
        need(36+j,1050,row['spread']>=0 and bool(want['reached']&(1<<j)))
        if not zoom and want['assigned']==m.COUNT:
            need(41+j,7000)
    need(9,850,v==2)
    if v==2:
        c=want['attempt']
        x,z=m.coord(c)
        position(9,*project(row,x,score.WORLD['levels'][c]*.3+.52,z))
    need(10,80,v==2 and want['prior']>=0)
    need(46,420,v==2 and row['clock']%30>=15 and want['accept']==0)
    need(11,4200,ruler)
    need(12,2200,ruler)
    need(13,520,ruler)
    if ruler:
        px,_=project(row,want['queryX']/240,0,7)
        position(13,px,0,3,1080)
    need(14,720,ruler or walk)
    need(15,680,v in (7,8))
    need(16,920,row['blocked']>=0)
    need(17,36*want['changed'],v==6 and want['changed']>0)
    for j,site in enumerate(row['places']):
        need(18+j,910,site>=0 and (not walk or j==1))
    need(22,410*want['crossings'],bool(want['crossings']) and not walk)
    need(23,195*want['links'],v==12)
    need(24,480*want['steps'],walk and want['steps']>0)
    need(25,560,walk)
    need(26,1050,bool(row['ghost']))
    need(27,1500,bool(row['roads']))
    if want['habitats']==5 and not walk:
        for tag in (28,29,30):
            need(tag,90)
    return dict(frame=i,id=row['id'],view=v,tick=row['tick'],clock=row['clock'],
                **{k:n for k,n in want.items() if k!='owner'},
                probe=want['owner'][score.ORIGIN],visible=safe[2:]),flags


def comparisons(ids,trace,hashes,flags):
    def state(i,t=60):
        return trace[ids[i,t]]['state']
    def same(a,b):
        return hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for a,b in ((3,4),(6,7),(7,8),(9,11),(14,16),(16,17),(18,20),(22,23),(23,24),(25,26),
                (27,29),(29,30),(30,31),(31,32),(33,35),(35,38),(39,41),(41,43),
                (43,46),(48,50)):
        if same((a,60),(b,60)):
            flags.append([a,b,'Missing visual change'])
    if not same((3,60),(53,60)):
        flags.append('Seed replay differs from first complete map')
    values=dict(probe=[state(i)['owner'][154] for i in (14,15,16,17)],
                x240=[state(i)['queryX'] for i in (14,16,17)],
                borders=[state(i)['borders'] for i in (11,20)],
                changed=state(20)['changed'],bossMask=state(29)['legal'],
                habitats=[state(i)['habitats'] for i in (23,24,25,26)],
                crossings=state(35)['crossings'],links=state(38)['links'],
                costs=[state(i)['cost'] for i in (41,43,46)],
                steps=[state(i)['steps'] for i in (41,43,46)],
                reached=state(50)['reached'],edges=state(53)['edges'],total=state(53)['total'])
    match(values,dict(probe=[2,2,0,0],x240=[1680,1800,1920],borders=[52,59],changed=29,
                      bossMask=11,habitats=[1,0,1,5],crossings=4,links=8,costs=[4,26,24],
                      steps=[1,5,13],reached=31,edges=38,total=58))
    return values
