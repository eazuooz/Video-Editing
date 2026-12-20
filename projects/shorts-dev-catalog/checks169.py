"""Read back actual IDs, swatches and coverage. Keep native surfaces separate from 64x48 counts."""
from hashlib import sha256
from math import cos, isclose, pi, sin
import score169 as score


TABLES=[0x241d32,0xa23529,0xf58c2c,0xfff4d9,0x241d32,0x235560,0x36b4a1,0xabffe0,
        0x241d32,0x624694,0xb985ff,0xefd9ff,0x241d32,0x883857,0xfb6d84,0xffbfa0]


def chips(row):
    v=row['view']
    if v in (3,4):
        return TABLES,TABLES
    if v in (6,7):
        code=[5,24,15] if row['green'] else [29,15,6]
        return code,[round(c*255/31)<<(16-j*8) for j,c in enumerate(code)]+[score.swatches(row)[2]]
    values=[] if 11<=v<=17 else score.swatches(row)
    return values,values


def fingerprint(kind,clock):
    return sha256(bytes(v+1 for v in score.pattern(kind,clock))).hexdigest()


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert report['vertices']==602 and report['triangles']==1152
    ref=score.expected(row)
    v,k,t=row['view'],row['kind'],row['clock']
    world=k in (4,5) and row['second']<0
    state=trace['state']
    assert state['colour']==ref['colour'] and state['scale']==ref['scale']
    shelf,colours=chips(row)
    assert state['shelf']==shelf
    assert state['triangles']==(1152 if world and k==5 else 0)
    assert state['quads']==((969 if k==4 else 0) if world else sum(map(sum,ref['counts'])))
    expected=ref['deck'] if world else []
    assert all(isclose(a,b,abs_tol=.000025) for a,b in zip(state['deck'],expected,strict=True))
    wave=row['wag']/60
    assert isclose(state['tail'],1.5*sin(2*pi*wave)*sin(pi*wave),abs_tol=1e-5)
    px,safe,paint,x0,y0,x1,y1=(trace[p] for p in ('pixels','safe','paint','left','top','right','bottom'))
    assert all(len(a)==40 for a in (px,safe,paint,x0,y0,x1,y1))
    assert all(type(n)==int and n>=0 for n in px+safe+paint)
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
    require(trace['chips']==colours,'Swatch RGB',trace['chips'],colours)
    for tag in range(1,40):
        require(px[tag]==safe[tag],'Outside guide',tag,px[tag],safe[tag])
        if tag<=16 or tag in (24,25):
            require(px[tag]==paint[tag],'Wrong palette or opacity',tag,px[tag],paint[tag])
        if px[tag]:
            x,y,r,b=box(tag)
            require(28<=x<=r<1052 and 150<=y<=b<930 and (r-x+1)*(b-y+1)>=px[tag],
                    'Safe bounds',tag,box(tag))
            if row['second']>=0 and tag<=16:
                require(y>=370 and b<710 and (r<516 if tag<=8 else x>=564),'Board collision',tag,box(tag))
    if world:
        assert not trace['masks']
        require(px[17]>4500,'Platform missing')
        require(not sum(px[9:17]),'Unexpected second fox')
        area=sum(px[1:9])+px[24]
        if k==4:
            ideal=969*13*13*cos(t*pi/240)
            require(abs(area-ideal)<1250,'Projected card',area,ideal)
            if t==120:
                require(area==0,'Nonzero card width',area)
        else:
            require(area>43500 and px[1]>1800,'Missing surface',area,px[1])
        if v==17:
            a,b=trace['stripes']
            require(px[24]==a+b and min(a,b)>1200 and px[25]>105000,
                    'Tip must cover both stripes',a,b)
        else:
            require(not (px[24] or px[25]),'Unexpected tip material')
    else:
        kinds=[k] if row['second']<0 else [k,row['second']]
        require(trace['masks']==[fingerprint(n,t) for n in kinds],'Cell index mismatch')
        pitch=ref['scale'] if k<=2 else ref['scale']//2
        for j,counts in enumerate(ref['counts']):
            actual=px[1+j*8:9+j*8]
            wanted=[n*pitch*pitch for n in counts]
            require(actual==wanted,'Cell coverage',j,actual,wanted)
        if row['second']<0:
            require(not sum(px[9:17]),'Unexpected second board')
    require(px[32]>=1300,'Reference box')
    centre(32,84,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,paint=paint,masks=trace['masks'],chips=trace['chips'],
                projectedDeck=state['deck'],cellCounts=[] if world else ref['counts'],
                stripes=trace['stripes'],nativeMesh=state['triangles']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        if image(i,29)==image(i,30):
            flags.append([i,'Expected transition missing'])
    for i in (37,38,39,40,43,44,46,47,48,49,52,56):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'No visible movement'])
    for i in (16,22):
        if at(i,29)['masks']!=at(i,30)['masks']:
            flags.append([i,'Swapping colours changed cells'])
    if at(45)['masks'][0]!=at(45)['masks'][1] or at(47)['masks'][0]==at(47)['masks'][1]:
        flags.append(['Rotation control failed'])
    if at(52,0)['stripes']!=at(52,60)['stripes']:
        flags.append(['Opacity changed tip silhouette'])
    for a,b in ((37,38),(38,39),(39,40),(43,44),(46,47),(47,48),(48,49),(51,52),(52,53)):
        if image(a,60)!=image(b,0):
            flags.append([a,b,'Pose jump'])
    return dict(paletteSwap=[ids[16,29],ids[16,30]],shadeSplit=ids[25,30],
                resampled=ids[32,30],edgeOn=[ids[40,60],ids[44,60]],cellPanels=[ids[i,60] for i in (45,47,50)],
                transparency=[ids[52,t] for t in (0,30,60)],
                note='Only D15 and D16 compare the two rotating subjects on a 64 by 48 sampling grid.')
