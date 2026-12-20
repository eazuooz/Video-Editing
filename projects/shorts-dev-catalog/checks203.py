"""Independent maze geometry, two native source reads, composite RGB and state checks."""
from math import isclose

import flip203 as model
import score203 as score


def rgb(colour):
    r,g,b=colour
    return r*65536+g*256+b


def geometry(row):
    e=score.expected(row)
    f=e['sample']
    split=e['split']
    weight=f['weight60']
    state={k:f[k] for k in ('pixel','solid','shown','weight60')}
    sources,points,tags,tones=[],[],[],[]
    for j,style in enumerate(('pixel','solid')):
        s=f[style]
        sources.extend(score.project(score.camera(row,j),s['x'],480,s['z']))
    def probe(pos,tag,colour):
        points.extend(pos)
        tags.append(tag)
        tones.append(colour)
    for j in range(2 if split else 1):
        layer=j if split else int(weight>=30)
        s=f['pixel' if layer==0 else 'solid'] if split else f['shown']
        cam=score.camera(row,layer)
        w=60*j if split else weight
        probe(score.project(cam,s['x'],480,s['z']),6,rgb(model.mix(*model.ROOF,w)))
        if 120<=row['clock']<=180:
            pos=score.project(cam,1260,720,s['door']-677)
            probe(pos,4,rgb(model.mix([208,80,128],[160,80,184],w)))
        cx=280+520*j
        for k in range(3):
            x=cx-119+k*42 if split else 415+k*55
            probe([x,203],14+k,0x40e474 if k<s['hp'] else 0x455668)
        a,width=(cx+44,124) if split else (645,180)
        probe([a+width*s['door']/1800,203],18,0x40e474 if s['latched'] else 0xdd7fc7)
    if not split and 13<=row['view']<=16:
        for k,w in enumerate((0,weight,60)):
            probe([230+245*k,863],21+k,rgb(model.mix(*model.ROOF,w)))
    state.update(split=split,tilt=e['tilt'],walls=[v for box in model.WALLS for v in box],
                 sources=sources,probes=points)
    return state,tags,tones


def validate(state,expected):
    assert set(state)==set(expected)
    for k,goal in expected.items():
        if k in ('sources','probes'):
            assert all(isclose(a,b,abs_tol=.002) for a,b in zip(state[k],goal,strict=True)),k
        elif k=='tilt':
            assert isclose(state[k],goal,abs_tol=1e-6)
        else:
            assert state[k]==goal,(k,state[k],goal)


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert (report['matching'],report['switchTick'],report['end'])==(241,150,240)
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
    def colours(name,expected):
        for j,(got,want) in enumerate(zip(trace[name],expected,strict=True)):
            require(all(abs(((got>>d)&255)-((want>>d)&255))<=2 for d in (0,8,16)),
                    'Colour readback',name,j,got,want)
    colours('sources',list(map(rgb,model.ROOF)))
    colours('tones',tones)
    require(trace['tags']==tags,'Hidden roof, door or gauge',trace['tags'],tags)
    count=2 if geo['split'] else 1
    require(px[1]>35000 and px[2]>1000,'Missing maze',px[1],px[2])
    require(px[6]>500*count,'Missing roof',px[6])
    require(min(px[14:17])>650*count and px[18]>550*count,'Unreadable gauges')
    if 120<=row['clock']<=180:
        require(px[4]>1000*count,'Door too small')
    if v==9:
        require(px[13]>1200,'Grid lines')
    if row['id']==32 and row['tick']==60:
        require(min(px[9],px[10],px[11])>400,'Tilted relief',px[9:12])
    if 13<=v<=16 and not geo['split']:
        require(min(px[21:24])>1900,'Channel swatches')
    else:
        require(sum(px[21:24])==0,'Unexpected swatches')
    require(px[32]>=1300,'Reference box')
    centre(32,85,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,pixel=geo['pixel'],solid=geo['solid'],shown=geo['shown'],
                weight60=geo['weight60'],split=geo['split'],tilt=geo['tilt'],sources=trace['sources'],
                probes=geo['probes'],tags=trace['tags'],tones=trace['tones']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Vertical orientation changed'])
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in score.SWITCH:
        if image(i,29)==image(i,30):
            flags.append([i,'Missing transition'])
    for i in (3,5,6,7,8,10,11,12,13,14,21,22,23,25,27,28,29,30,31,32,
              33,34,43,45,46,47,50,51,52,54,56):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Movement not visible'])
    for a,b in (((4,30),(37,60)),((19,29),(36,60)),((26,60),(41,60)),((35,60),(36,60)),
                ((44,60),(46,60)),((46,60),(49,60)),((47,60),(50,60)),((37,60),(55,60))):
        if image(*a)!=image(*b):
            flags.append([a,b,'Checkpoint mismatch'])
    if image(19,60)==image(37,60):
        flags.append(['Missed update did not change the switched view'])
    return dict(pause=ids[10,60],drift=[ids[19,29],ids[19,30]],
                shared=[ids[37,29],ids[37,30]],tilted=ids[32,60],
                colours=[ids[45,0],ids[45,60],ids[46,60],ids[47,30],ids[47,60]],
                finish=ids[53,60],note='Readback of two original maze outputs. Shared RGB example only.')
