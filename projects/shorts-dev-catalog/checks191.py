"""Compare the native signals, plate contact and visible colours with the CPU trial."""
from math import isclose
import score191 as score


METER=(8,9,10,14)
RGB={3:0xce834d,4:0xbacdda,5:0x85f4fc,6:0x1e96ef,7:0x45d4ff,11:0x507486,12:0xffcc58}


def geometry(row):
    stages=[]
    probes=[]
    tags=[]
    v=row['view']
    for j,f in enumerate(score.expected(row)):
        cam=score.lens(row,j)
        def point(tag,x,y,z=0):
            probes.extend(score.project(cam,x,y,z))
            tags.append(tag)
        d={k:(-1 if val is None else val) for k,val in f.items() if k not in ('case','tick')}
        stages.append(dict(d,camera=cam))
        point(3 if f['plate']=='wood' else 4,-290,f['top']-58,-165)
        if f['wet']:
            point(7,313,f['top']-8,-179)
        if f['source']=='ice':
            point(5,0,1335,-113)
        if f['drop'] is not None or f['source']=='water':
            point(6,0,(1225 if f['drop'] is None else f['drop'])+94)
        if v in METER:
            mx=cam[0]-(213 if row['right'] else 276)
            probes.extend([mx,655,mx,336])
            tags.extend([12 if f['dose'] else 11,12 if f['dose']==30 else 11])
    bridge=row['tick'] if row['id']==46 else 60 if row['id']==47 else 0
    flash=int(row['id']==47 and row['tick']>=30)
    return dict(stages=stages,probes=probes,tags=tags,bridge=bridge,flash=flash)


def validate(state,geo):
    assert state['bridge']==geo['bridge'] and state['flash']==geo['flash']
    assert all(isclose(a,b,abs_tol=.002) for a,b in zip(state['probes'],geo['probes'],strict=True))
    for actual,want in zip(state['stages'],geo['stages'],strict=True):
        for key,value in want.items():
            if key=='camera':
                assert all(isclose(a,b,abs_tol=.0001) for a,b in zip(actual[key],value,strict=True))
            else:
                assert actual[key]==value,(key,actual[key],value)


def tone(rgb,tag):
    for shift in (0,8,16):
        a=(rgb>>shift)&255
        b=(RGB[tag]>>shift)&255
        if abs(a-b)>max(6,.29*b):
            return False
    return True


def assess(row,i,trace,report):
    assert trace['frame']==i and trace['pose']==row and trace['parcels']==1
    assert trace['orientation'] in (1,-1)
    assert [trace[k] for k in ('cx','cz','elevation','span')]==[0,0,90,1080]
    assert isclose(trace['seconds'],row['clock']/report['hz'],abs_tol=1e-5)
    assert (report['tank'],report['contact'],report['pulse'],report['threshold'])==(1225,12,24,30)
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
    require(trace['tags']==geo['tags'],'Wrong surface',trace['tags'],geo['tags'])
    require(len(trace['tones'])==len(geo['tags']) and all(tone(rgb,t) for rgb,t in
            zip(trace['tones'],geo['tags'])),'Wrong surface colour',trace['tones'])
    if v==15:
        require(px[20]>12000 and px[21]>12000 and px[22]>16000,'Metal comparison')
        require((px[23]>2800)==bool(geo['flash']),'Lightning symbol')
        require(not sum(px[1:18]),'Greenhouse mixed with diagram')
    else:
        stages=geo['stages']
        require(px[1]>67000 and px[2]>9200,'Cabinet missing')
        def count(key,predicate):
            return sum(predicate(s[key]) for s in stages)
        def mask(tag,n,area):
            require(px[tag]>=n*area if n else not px[tag],'Visibility',tag,n,px[tag])
        for tag,area in ((3,5100),(4,5100),(5,3600),(6,1700),(7,1400)):
            mask(tag,geo['tags'].count(tag),area)
        mask(8,count('lit',bool),3800)
        mask(9,count('lit',bool),700)
        mask(10,count('high',lambda x:x>0),160)
        mask(14,count('lamp',bool),500)
        mask(15,count('pulse',bool),700)
        if v in METER:
            cells=sum(s['dose'] for s in stages)
            require(px[12]==cells*34*8,'Meter disagrees with dose',cells,px[12])
        else:
            require(px[11]==px[12]==0,'Unexpected meter')
        if v==3:
            require(px[16]>150,'Contact marker missing')
        if v==11 and stages[0]['drop']>=0:
            require(px[17]>180,'Drop marker missing')
    require(px[32]>=1300,'Reference box')
    centre(32,540 if row['right'] else 105,864,18)
    for tag,x,y in ((33,48,177),(34,1032,906)):
        require(px[tag]==144,'Orientation fiducial',tag)
        centre(tag,x,y)
    return dict(index=i,pose=row,visible=px,clock=row['clock'],stages=state['stages'],
                tags=trace['tags'],tones=trace['tones'],bridge=state['bridge'],flash=state['flash']),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Orientation changed'])
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    for i in (29,34,47,49,50,54):
        if image(i,29)==image(i,30):
            flags.append([i,'Transition not visible'])
    for i in (3,4,5,10,14,25,28,31,32,33,38,41,44,46,48,52,53):
        if len({image(i,t) for t in (0,30,60)})<3:
            flags.append([i,'Motion not visible'])
    for a,b in (((21,0),(51,60)),((25,60),(30,0)),((53,60),(54,0)),((55,60),(56,60))):
        if image(*a)!=image(*b):
            flags.append([a,b,'Same experiment diverged'])
    return dict(contact=ids[10,60],materials=ids[16,60],wet=ids[19,60],rise=ids[25,60],
                heater=[ids[29,t] for t in (29,30)],melt=ids[31,60],
                arrival=[ids[34,t] for t in (29,30)],counter=ids[38,60],manual=ids[41,60],
                metal=ids[44,60],tie=[ids[49,60],ids[50,60]],end=ids[56,60],
                note='Local switch model only. Game behaviour and actual playback remain unreviewed.')
