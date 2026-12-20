"""Check the arch against a second, CPU-computed partition and support graph."""
from math import isclose
import arch187 as model
import score187 as score


TINTS=(0x348eac,0xf2af50,0x64c8af,0xe36c52,0xeac377,0x51bdd2,
       0xf0b667,0xd85651,0x73cdb9,0xf1aa50,0x348eac)
BLOCKS=(0xdf6b50,0x59b5ca,0xb68bdf,0x60cca0,0xffcf68)


def geometry(row):
    e=score.expected(row)
    n=row['points']
    inset=row['view'] in (11,12)
    local=[]
    for u,v in model.MOTIF[:n]:
        x,scale=(786,526) if inset else (540,895)
        local.extend([x+scale*u,530-scale*v])
    actors=[]
    for rec in e['actors']:
        f=rec['frame']
        cut=f['cut']
        marks=[a for r in f['decals'] for a in (r['site'],r['radius'])]
        sides=(40+sum(map(len,score.local(row['host'],n)))) if inset else (44 if cut else len(model.OUTLINE))
        actors.append(dict(split=bool(cut),cut=cut,roots=rec['roots'],dust=f['dust'],
                           shifts=sum(rec['shift'],[]),centres=rec['centres'],camera=rec['camera'],
                           marks=marks,links=10-len(cut),pieces=15 if inset else (11 if cut else 1),
                           sideFaces=sides))
    return dict(actors=actors,areas=e['areas'],localSites=local,
                unchanged=10 if inset else 0,parts=15 if inset else (n or 11),tests=n*(n-1),
                frontArea=sum(map(model.area,model.CELLS)),outlineArea=model.area(model.OUTLINE))


def validate(actual,expected):
    for k,want in expected.items():
        got=actual[k]
        if k=='actors':
            for a,b in zip(got,want,strict=True):
                validate(a,b)
        elif k in ('areas','localSites','centres','shifts','camera','marks'):
            tol=.002 if k in ('centres','localSites') else .00001
            assert len(got)==len(want) and all(isclose(x,y,abs_tol=tol) for x,y in zip(got,want)),(k,got,want)
        elif k in ('frontArea','outlineArea'):
            assert isclose(got,want,abs_tol=.00001)
        else:
            assert got==want,(k,got,want)


def close_colour(rgb,target):
    return all(abs(((rgb>>b)&255)-((target>>b)&255))<=23 for b in (0,8,16))


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert (report['sites'],report['links'],report['area'],report['piecesArea'])==(11,10,6.491597,6.491597)
    state=trace['state']
    geo=geometry(row)
    validate(state,geo)
    px,safe,x0,y0,x1,y1=(trace[p] for p in ('pixels','safe','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,x0,y0,x1,y1))
    assert all(type(n)==int and n>=0 for n in px+safe)
    assert sum(px)==1080**2 and sum(safe)==1024*780
    flags=[]
    def require(ok,reason,*info):
        if not ok:
            flags.append([i,reason,*info])
    def box(tag):
        return [x0[tag],y0[tag],x1[tag],y1[tag]]
    def centre(tag,x,y,tol=1.5):
        require(abs(x0[tag]+x1[tag]+1-2*x)<2*tol and abs(y0[tag]+y1[tag]+1-2*y)<2*tol,
                'Projection',tag,[x,y],box(tag))
    for tag in range(1,40):
        require(px[tag]==safe[tag],'Outside guide',tag,px[tag],safe[tag])
        if px[tag]:
            x,y,r,b=box(tag)
            require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                    'Safe bounds',tag,box(tag))
    v=row['view']
    n=row['points']
    actors=geo['actors']
    if n:
        require(trace['dots']==list(range(25,25+n)),'Wrong points',trace['dots'])
        for j,(x,y) in enumerate(zip(geo['localSites'][::2],geo['localSites'][1::2])):
            centre(25+j,x,y)
            require(px[25+j]>520 and px[20+j]>5400,'Small region or point',j)
        if n==5:
            require(px[13]>8000,'Partition edges missing')
    else:
        require(not trace['dots'],'Extra points')
    palette=TINTS if v==8 else BLOCKS if n==5 else ()
    base=1 if v==8 else 20
    require(trace['colourTag']==list(range(base,base+len(palette))),'Wrong region at colour probe')
    require(len(trace['colour'])==len(palette) and all(close_colour(rgb,target) for rgb,target in
            zip(trace['colour'],palette)),'Wrong palette')
    if v in score.DUAL:
        require(px[31]>1600,'Comparison divider missing')
    if actors:
        if v<7 and not actors[0]['split']:
            require(px[12]>56000 and not px[13],'Intact shell lost')
        else:
            require(sum(px[1:12])>27500 and px[13]>1800,'Piece outlines missing')
        if v in (11,12):
            require(not px[row['host']+1] and all(px[k+1]>3000 for k in range(11) if k!=row['host']),
                    'Panel replacement')
            if row['id']>34 or row['id']==34 and row['tick']>=30:
                require(px[31]>1600,'Selected panel missing')
        if v in score.GRAPH:
            require(px[14]>2200 and px[16]>650,'Links or foot markers missing')
            require((px[15]>300)==any(a['cut'] for a in actors),'Cut markers')
        if v in (3,4,5,6,7):
            require((px[17]>140)==bool(actors[0]['marks']),'Tap detail')
    dust=v==5 and actors[0]['dust']
    if dust:
        require(px[18]>500 and px[19]>300,'Puff missing')
    else:
        require(px[18]+px[19]==0,'Unexpected dust')
    require(px[32]>=1300,'Reference box')
    centre(32,84,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,parts=geo['parts'],tests=geo['tests'],areas=state['areas'],
                dots=trace['dots'],colour=trace['colour'],cuts=[a['cut'] for a in actors],
                roots=[a['roots'] for a in actors],sideFaces=[a['sideFaces'] for a in actors]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        if image(i,29)==image(i,30):
            flags.append([i,'Missing transition'])
    for i in (3,4,5,8,11,13,16,17,20,23,43,50,52):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Movement not visible'])
    for a,b in (((5,60),(6,0)),((7,60),(8,0)),((14,0),(14,60)),((29,60),(30,0)),
                ((35,60),(38,60)),((41,60),(54,0)),((43,60),(55,30)),((50,60),(56,60))):
        if image(*a)!=image(*b):
            flags.append([a,b,'Replay mismatch'])
    return dict(swap=[ids[7,t] for t in (29,30)],preset=ids[11,60],local=ids[20,60],
                nearby=[ids[23,60],ids[26,60]],detail=[ids[i,60] for i in (29,32,34,35,38)],
                support=[ids[44,60],ids[49,29],ids[49,30],ids[50,60],ids[53,60]],
                note='Toy panel rules. Precut replacement, a separate local recut and a fresh support test.')
