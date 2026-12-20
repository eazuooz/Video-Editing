"""201. Independent gait, sign, wall and footprint diagnostics in visible pixels."""
import math
from functools import lru_cache
import aisle201 as model
import score201 as score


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
        raise ValueError('Different aisle experiment')
    return score.state(row)


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    r=score.state(row)
    assert row['scene'] in model.SCENES and r['wall']==(len(r['units'])==1)
    if r['test'] and r['overlap']:
        assert r['recovering'] and r['targets']==[-.35,.35]
    if r['air']:
        assert not r['test'] and not r['overlap']
    for j,u in enumerate(r['units']):
        x=540+score.SCALE*u['x']
        y=score.SIGNS[j]
        assert 28+62<x<1052-62 and 156+25<y<604-25
        if r['wall']:
            assert u['x']<=-.5 and u['ignore']
        if u['kind']!='worker':
            assert not u['cargo'] and not u['ignore'] and u['feet']==[0.]*4
            continue
        assert u['ignore']==(u['job'] in model.JOBS)
        feet=u['feet']
        assert min(feet[1::2])==0 and max(feet[1::2])<=.075
        for step,h in zip(feet[::2],feet[1::2]):
            dip=.18*max(feet[1::2])
            assert math.hypot(step,.404-dip-.068-h,.004)<2*.204
            assert math.hypot(.064-.78*step,.69-.416,.028)<2*.19
            assert abs(step+.018)+.0875<.35
    mask=footprint(r)
    assert sum(mask)==1024*247 and min(mask)>=0
    assert (mask[3]>0)==(r['overlap'] or r['air'] and r['gap']==-1 and
                         abs(r['units'][0]['x']-r['units'][1]['x'])<.7)
    if r['aligned']:
        assert mask[1]==mask[2]==0


@lru_cache(maxsize=1024)
def _counts(centres,wall):
    """Count visible analytic footprints at pixel centres with exact tenths
    of a pixel. The independent check never rasterizes an image or uses a GPU.
    A 25 mm step is 4.4 px, and the contact radius is 61.6 px.
    """
    a=b=both=0
    for y in range(736,860):
        span=math.isqrt(616**2-(10*y+5-7980)**2)
        spans=[((x-span+4)//10,(x+span-5)//10+1) for x in centres]
        l,h=spans[0]
        a+=h-l
        if wall:
            assert h<=514
        if len(spans)>1:
            u,v=spans[1]
            b+=v-u
            both+=max(0,min(h,v)-max(l,u))
    # The 30 cm wall covers 52 columns at 176 px/m, centred on x=540.
    solid=52*176 if wall else 0
    return (1024*247-a-b+both-solid,a-both,b-both,both,solid)


def centres(r):
    return tuple(5400+44*round(40*u['x']) for u in r['units'])


def footprint(r):
    return _counts(centres(r),r['wall'])


def probe(r):
    dots=centres(r)
    return [30+sum(1<<j for j,x in enumerate(dots) if (10*(c//10)+5-x)**2+25<=616**2)
            for c in dots]


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    s=expected(row,report)
    compare(trace['state'],s)
    assert trace['frame']==i and trace['orientation'] in (-1,1)
    assert trace['crates']==1+sum(u['cargo'] for u in s['units'])
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=v<=p for c,v,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*(780-68)
    flags=[]
    for tag in range(1,48):
        if not pixels[tag]:
            continue
        l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
        lo,hi=(156,603) if tag<30 else (675,921)
        if not (clear[tag]==pixels[tag] and 28<=l<=h<1052 and lo<=t<=b<=hi
                and pixels[tag]<=(h-l+1)*(b-t+1)):
            flags.append([i,'Surface outside view',tag,l,h,t,b])

    def need(tag,minimum,show=True):
        if (clear[tag]<minimum if show else pixels[tag]>0):
            flags.append([i,'Coverage',tag,clear[tag],minimum if show else 0])
    for tag,n in ((2,46000),(3,1100),(20,1100),(24,1200)):
        need(tag,n)
    need(1,16000,not s['air'])
    need(5,600)
    need(7,7000,s['wall'])
    need(21,1100,not s['wall'])
    count=len(s['units'])
    assert all(len(trace[k])==count for k in ('markTags','markRgb','centres','wings'))
    # At coincidence the 3D bodies can hide each other. Test their visible
    # union, each distinct sign and both projected footprints in that case.
    close=count==2 and abs(s['units'][0]['x']-s['units'][1]['x'])<.7
    if close and clear[10]+clear[15]<3200:
        flags.append([i,'Missing body silhouettes'])
    for j,u in enumerate(s['units']):
        tag=10+5*j
        if not close:
            need(tag,2800)
            need(tag+1,95 if s['air'] else 280)
            if u['kind']=='worker':
                need(tag+2,440)
                need(tag+3,110)
            if u['cargo']:
                need(tag+4,380)
        elif not s['air'] and sum(clear[t] for t in (11,16))<320:
            flags.append([i,'Hidden limbs or guard'])
        x=540+score.SCALE*u['x']
        y=score.SIGNS[j]
        l,h,t,b=[trace[k][20+j] for k in ('left','right','top','bottom')]
        if abs(l+h+1-2*x)>2.1 or abs(t+b+1-2*y)>2.1:
            flags.append([i,'Sign displaced',j,l,h,t,b,x,y])
        wing=1 if u['vx']<0 else 2 if u['vx']>0 else 3
        if trace['wings'][j]!=wing:
            flags.append([i,'Motion sign',j,trace['wings'][j],wing])
        if trace['markTags'][j]!=20+j or trace['markRgb'][j]!=u['rgb']:
            flags.append([i,'Worker identity',j,trace['markTags'][j],trace['markRgb'][j]])
    expected_counts=footprint(s)
    if tuple(pixels[30:35])!=expected_counts:
        flags.append([i,'Footprint areas',pixels[30:35],list(expected_counts)])
    if trace['centres']!=probe(s):
        flags.append([i,'Map centres',trace['centres'],probe(s)])
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],
                scene=row['scene'],checksUnits=s['test'],blockedBy=s['block'],gap=s['gap'],
                overlap=s['overlap'],aligned=s['aligned'],recovering=s['recovering'],
                jobs=[u['job'] for u in s['units']],metres=[u['x'] for u in s['units']],
                speeds=[u['vx'] for u in s['units']],bodyPixels=[clear[10],clear[15]],
                footprintPixels=pixels[30:35],ground=not s['air']),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1

    def at(i,t=60):
        return trace[ids[i,t]]['state']

    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']

    assert [at(i)['block'] for i in (8,17,32,33,47)]==['unit','none','unit','none','wall']
    assert at(17)['gap']==0 and at(18)['overlap'] and at(20)['aligned']
    assert not at(21)['overlap'] and at(21)['gap']==0
    assert not at(20)['test'] and at(26)['test'] and at(26)['recovering']
    assert at(26)['aligned'] and not at(29)['recovering'] and at(29)['gap']==0
    assert [u['x'] for u in at(29)['units']]==score.MODEL['stop']['slots']
    assert [u['x'] for u in at(23)['units']]==score.MODEL['haul']['final']
    for i in (34,37,41):
        assert at(i)['aligned'] and at(i)['units'][1]['kind']=='guard' and not at(i)['test']
    assert [at(i)['test'] for i in (39,40,42,43)]==[True,False,False,True]
    assert at(47)['units'][0]['ignore'] and at(47)['wall']
    assert at(50)['air'] and at(50)['aligned'] and not at(50)['overlap']
    assert at(54)['test'] and not at(55)['test']
    for a,b in ((8,17),(17,18),(20,21),(20,26),(26,29),(32,33),(34,35),
                (34,37),(39,40),(41,44),(32,47),(49,50),(54,55)):
        if image(a)==image(b):
            flags.append([a,b,'Missing visual change'])
    for a,b in ((8,10),(10,54),(20,55),(32,39),(50,53)):
        if image(a)!=image(b):
            flags.append([a,b,'Changed repeated experiment'])
    return dict(aisleWidthCm=100,diameterCm=70,recoveryCm=35,coincidence=84,
                firstOverlap=71,lastOverlap=97,guardBlocked=56,wallBlocked=64,
                airSeparate=True,gameImplementationMeasured=False)
