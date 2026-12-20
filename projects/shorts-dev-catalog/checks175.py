"""Compare independent clocks, grip targets, rendered lamps and visible tags."""
from functools import lru_cache
from math import isclose
import seat175 as model
import score175 as score

expected=score.expected
COLORS=(0x496779,0x5cf1c3,0xff634c,0xffbe43)


@lru_cache(None)
def reference():
    return model.report()


def camera(row):
    solo=row['view']<=15
    scale=420 if solo else 195
    return dict(cx=(160 if solo else 115)/scale,cz=(504 if solo else 450)/scale,
                span=1080/scale,elevation=30,seconds=row['clock']/60)


def physical(row):
    f=score.frame(row)
    if row['view']>=16:
        return []
    return [*f['handsCm'][0],*f['handsCm'][1],*f['cupCm'],*f['bookCm'],
            *f['gazeCm'],f['cupTilt'],f['bookTilt']]


def markers(row):
    f=score.frame(row)
    if row['view']>=16:
        return {32+j:(score.pair_x(x),841+41*j) for j,x in enumerate(f['xCm'])}
    eye=(0,125,17)
    result={16:score.project(f['cupCm']),17:score.project(f['bookCm']),
            18:score.project([a+.55*(b-a) for a,b in zip(eye,f['gazeCm'])])}
    for j,(x,y,z) in enumerate(f['handsCm']):
        result[14+j]=score.project((x+(-5 if j==0 else 5),y,z+7.1))
    return result


def grid(row):
    v=row['value']
    if row['mode']==1:
        return [12*30*26,12*30*26,8*28]
    if row['mode']==2:
        return [v*26*30,(20-v)*26*30,0]
    if row['mode']==3:
        return [max(0,v-1)*66*32,(9-v)*66*32,int(v>0)*66*32]
    return [0,0,0]


def center(tr,tag):
    n=tr['pixels'][tag]
    return [round(tr[k][tag]/n+.5,3) for k in ('sumX','sumY')] if n else None


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    assert all(isclose(tr[k],v,abs_tol=.0001) for k,v in camera(row).items())
    state=dict(tr['state'])
    measure=state.pop('measure')
    assert state==expected(row)
    assert len(measure)==len(physical(row)) and all(abs(a-b)<.001 for a,b in zip(measure,physical(row)))
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==35 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    def point(k,xy,lo,hi):
        actual=center(tr,k)
        if not lo<=pix[k]<=hi or not actual or max(abs(a-b) for a,b in zip(actual,xy))>.75:
            fail('Marker occluded or misplaced',k,actual,xy,pix[k])
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                            and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    if pix[0] or pix[3]<2000 or pix[4]<700:
        fail('Missing room, shared asset or stool',pix[:5])
    lamps=score.circuit(row)
    if tr['cells']!=[21,22,23,24] or tr['colors']!=[COLORS[t] for t in lamps]:
        fail('Condition lamps disagree',tr['cells'],tr['colors'])
    for j in range(4):
        point(21+j,(95+245*j,207),970,1050)
    if pix[26:29]!=grid(row) or bool(pix[25])!=bool(row['mode']):
        fail('Switch or pair matrix',pix[25:29],grid(row))
    if row['mode']==1:
        point(28,(57,325+39*row['value']),224,224)
    if (pix[29]<600 if row['focus'] else pix[29]!=0):
        fail('Object locator',row['focus'])
    for k,xy in markers(row).items():
        lo,hi=(570,650) if k>=32 else (120,185)
        point(k,xy,lo,hi)
    if row['view']<=15:
        for k,n in ((5,4000),(6,13000),(7,650),(8,700),(9,110),(10,12000),(12,300),(13,300)):
            if pix[k]<n:
                fail('Hand, prop, resident or gaze hidden',k,pix[k])
        if pix[11] or any(pix[30:]):
            fail('Unexpected second resident or floor gauges')
    else:
        if abs(state['x']-state['y'])>=60 and min(pix[10],pix[11])<5000:
            fail('Resident missing in separated pose',pix[10:12])
        if sum(pix[10:12])<6000:
            fail('Both residents missing')
        if bool(pix[30])!=(state['count']==1) or bool(pix[31])!=(state['count']==2):
            fail('Seat count warning')
        if (pix[31] and pix[31]<1200) or (pix[30] and pix[30]<480):
            fail('Seat signal obscured')
        if pix[34]!=78*12*int(state['owner']>=0):
            fail('Reservation stripe',pix[34])
        if state['b']==2 and pix[7]<80:
            fail('B has no cup')
        if any(pix[12:19]):
            fail('Unexpected close-up tags')
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],clock=row['clock'],
                case=model.CASES[row['scene']],state=state,measurement=measure,
                marks={str(k):center(tr,k) for k in markers(row)},lamps=tr['colors'],
                grid=pix[26:29],sameSpot=state['count']==2),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def clock(i,t):
        return next(r for r in trace if r['pose']['id']==i and r['pose']['clock']==t)
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Camera orientation changed')
    for i in (3,4,5,11,12,13,14,33,36,39,42,43,44,45,49,50,51,52,53,54,55,56):
        if image(i,0)==image(i,60):
            flags.append([i,'Missing change'])
    switch=[at(41),at(42),at(44),at(45)]
    held=[[r['state'][k] for k in ('left','right')] for r in switch]
    if held!=[[0,1],[0,0],[2,2],[2,2]]:
        flags.append(['Grip order',held])
    cup=[center(r,16) for r in switch]
    book=[center(r,17) for r in switch]
    if cup[1:]!=[cup[1]]*3 or book[:3]!=[book[0]]*3 or cup[0]==cup[1] or book[2]==book[3]:
        flags.append(['Cup must settle before the book moves',cup,book])
    if at(33)['colors']!=[COLORS[j] for j in (1,0,2,2)] or at(45)['state']['active']!=9:
        flags.append('Conflicts or final seated reading missing')
    transfer=[clock(56,t) for t in (179,180,299,300)]
    allocation=[[r['state'][k] for k in ('owner','count')] for r in transfer]
    if allocation!=[[0,1],[1,0],[1,0],[1,1]]:
        flags.append(['Release and reassignment',allocation])
    overlap=clock(53,120)
    if overlap['state']['count']!=2 or center(overlap,32)!=[425,841] or center(overlap,33)!=[425,882]:
        flags.append('Overlapping assignment missing')
    return dict(switches=[at(i)['pose']['value'] for i in (12,13,14)],
                countedPairs=sum(at(50)['pixels'][26:29])/(66*32),
                grips=held,cup=cup,book=book,allocatedAndSeated=allocation,
                transitionTicks=[r['pose']['clock'] for r in switch],overlapTick=overlap['pose']['clock'])
