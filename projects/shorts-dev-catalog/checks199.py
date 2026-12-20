"""Cross-check race rules, per-camera state, masks and illuminated controls."""
from math import atan2,degrees,isclose
from struct import pack,unpack

import lap199 as model
import score199 as score


GOLD,MINT,PAPER=0xffce54,0x43e6d3,0xfff9e4


def geometry(row):
    i,v,t,k=(row[key] for key in ('id','view','clock','tick'))
    cars,points,tags,tones=[],[],[],[]
    def probe(x,y,tag,colour):
        points.extend([x,y])
        tags.append(tag)
        tones.append(colour)
    def key(name):
        return (1 if name[0]=='L' else 2)*(-1 if name.endswith('-') else 1)
    for target in score.expected(row):
        f=target['model']
        s={n:target[n] for n in ('kind','view','t','projected','clip')}
        s.update({n:f[n] for n in ('hz','step','x','z','vx','steer')})
        s.update(lane={'left':-1,'right':1,'':0}[f['lane']],
                 crossing=f['gateX'] if f['gateX'] is not None else -(2**31),
                 edges=list(map(key,f['events'])),held=list(map(key,f['held'])),
                 yaw=degrees(atan2(f['vx'],3000)),roll=f['z']/144)
        cars.append(s)
        probe(*target['probe'],8,GOLD if s['kind'] in ('original','replay') else MINT)
    sums=model.rounding()
    bits=[unpack('<i',pack('<f',number))[0] for number in sums['float32']]
    if v in (14,15,16):
        for j,number in enumerate(sums['float32']):
            left=v==15 and (i>45 or k>=30) and number<0
            probe(829+(-38 if left else 38),406+j*320,21+j,0xf87856 if left else MINT)
    if v in (3,4,5) and (i>10 or i==10 and k>=30):
        for j,(stamp,_,_) in enumerate(model.EDGES):
            probe(111,327+j*79,14+j,GOLD if stamp==t else MINT if stamp<t else 0x587288)
    if len(cars)==2:
        for j,s in enumerate(cars):
            x=280+520*j
            if v==8:
                probe(x+60*s['x'],790,23+j,tones[j])
            elif v in (10,11):
                probe(x+51*s['steer'],783 if s['steer'] else 773,25+j,tones[j] if s['steer'] else PAPER)
            elif v in (12,13):
                n=s['step']
                probe(x-134+round(268*min(n,30)/30),763,27+j,PAPER if n<30 else GOLD if n==30 else MINT)
    if v in (7,9,11,13) or i==24:
        for s,(_,time,view,x,y,scale,*_) in zip(cars,score.layout(row),strict=True):
            assert view=='top'
            if 5950<=s['z']<=6000:
                for sign in (-1,1):
                    probe(x+sign*1.76*scale,y-scale*(6-time*.05),11 if sign==-1 else 12,
                          MINT if sign==s['lane'] else 0x688394)
    return dict(cars=cars,probes=points,matched=211,floatBits=bits,integers=sums['integerMM']),tags,tones


def validate(state,geo):
    def close(a,b):
        return isclose(a,b,abs_tol=.002)
    assert set(state)==set(geo)
    for key in ('floatBits','integers','matched'):
        assert state[key]==geo[key],key
    assert all(close(a,b) for a,b in zip(state['probes'],geo['probes'],strict=True))
    for got,want in zip(state['cars'],geo['cars'],strict=True):
        assert set(got)==set(want)
        for key,expected in want.items():
            if key=='projected':
                assert all(isclose(a,b,abs_tol=.00001) for a,b in zip(got[key],expected,strict=True))
            elif key in ('yaw','roll'):
                assert isclose(got[key],expected,abs_tol=.0001)
            else:
                assert got[key]==expected,(key,got[key],expected)


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert (report['matchingStates'],report['gateTick'],report['end'])==(211,120,210)
    geo,tags,tones=geometry(row)
    validate(trace['state'],geo)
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
    require(trace['tags']==tags,'Hidden instruments or roof',trace['tags'],tags)
    for j,(got,want) in enumerate(zip(trace['tones'],tones,strict=True)):
        require(all(abs(((got>>d)&255)-((want>>d)&255))<=2 for d in (0,8,16)),
                'Unexpected lamp colour',j,got,want)
    cars=geo['cars']
    if cars:
        require(px[1]>48000 and px[2]>2500,'Track missing',px[1:3])
        require(px[8]>=300*len(cars),'Hidden roof centre',px[8])
        require(min(px[7],px[9])>=360,'Cab or wheels missing',px[7],px[9])
        for tag,choices in ((5,('original','replay')),(6,('offset','reverse','slow'))):
            count=sum(a['kind'] in choices for a in cars)
            require(px[tag]>=600*count if count else px[tag]==0,'Car paint',tag,count,px[tag])
        if any(s['z']==6000 for s in cars):
            require(px[3]>=1000 and px[4]>300,'Missing switch at six metres')
    else:
        require(sum(px[1:13])==0,'Unexpected track')
        require(px[20]>170000 and min(px[21],px[22])>=800,'Unreadable arithmetic')
    if 3<=v<=5:
        require(px[13]>130000,'Record sheet')
        require(min(px[14:20])>=420 if len(tags)==7 else sum(px[14:20])==0,'Event list')
    if v==8 and len(cars)==2:
        for j,s in enumerate(cars):
            centre(23+j,280+j*520+s['x']*60,790)
    if v in (10,11):
        for j,s in enumerate(cars):
            tag=25+j
            require(px[tag]>=700,'Steering indicator',tag)
            if s['steer']:
                x,_,r,_=box(tag)
                centreX=280+520*j
                require(x<=centreX-65 and r>=centreX+65,'Short arrow',tag)
    if v in (12,13):
        for j,s in enumerate(cars):
            centre(27+j,geo['probes'][4+2*j],763)
    require(px[32]>=1300,'Reference box')
    centre(32,85,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,cars=cars,probes=geo['probes'],tags=trace['tags'],
                tones=trace['tones'],matched=geo['matched'],floatBits=geo['floatBits']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        if image(i,29)==image(i,30):
            flags.append([i,'Missing transition'])
    for i in (3,4,8,12,13,14,15,17,18,19,20,21,23,27,28,29,30,34,35,36,37,39,40,41,51,54,55,56):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Movement not visible'])
    for a,b in (((4,60),(5,29)),((5,30),(24,60)),((11,60),(12,0)),
                ((19,60),(20,0)),((23,0),(24,60)),((6,60),(55,60)),((53,0),(52,60))):
        if image(*a)!=image(*b):
            flags.append([a,b,'Replay or seam mismatch'])
    return dict(cameras=[ids[5,29],ids[5,30]],tape=ids[16,60],original=ids[20,60],
                offset=[ids[26,60],ids[27,60],ids[29,60]],order=[ids[32,60],ids[33,60],ids[35,60]],
                rate=[ids[38,60],ids[40,60]],rounding=ids[47,60],samples=ids[53,60],
                note='Synthetic track rules. Positions and inputs are independent of the viewing angle.')
