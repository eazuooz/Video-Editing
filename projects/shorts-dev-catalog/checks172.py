"""Check the two clocks, finite disk contact, rigid links, markers and HUD."""
import math
import drum172 as model

import score172 as score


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
        assert type(actual) in (float,int) and math.isclose(actual,want,abs_tol=0.00001),(field,actual,want)
    else:
        assert type(want)==type(actual) and want==actual,(field,actual,want)


def expected(row,report):
    if report!=score.MODEL:
        raise ValueError('Different drum model')
    return [score.state(row,j) for j in range(2)]


def probes(row,j,r):
    c,s,_=score.lens(row['view'])
    bx,by=score.BASE[j],score.SCALE
    nx,ny,_=r['normal']
    x,y,z=r['face']
    dx,dy,dz=r['cameraOffset']
    angle=math.radians(r['clockDeg'])
    return [score.project(row,j,r,r['bulb']),
            score.project(row,j,r,(x+.31*ny,y-.31*nx,z-.17)),
            (899-by*(c*dx-s*dz),bx-78+by*dy),
            (970+29*math.sin(angle),bx-117-29*math.cos(angle)),
            score.project(row,j,r,r['pivot'])]


def validate_pose(row):
    compare(row,score.pose(row['id'],row['tick']))
    for j,r in enumerate(expected(row,score.MODEL)):
        base=score.BASE[j]
        def fit(x,y,d):
            assert 282+d<x<1039-d and abs(y-base)+d<183,(row,j,x,y,d)
        for (x,y),radius in zip(probes(row,j,r),(21,9,22,7,16)):
            fit(x,y,radius)
        for part,d in (('grip',19),('shoulder',20),('elbow',19),('center',116)):
            fit(*score.project(row,j,r,r[part]),d)
        for k in range(0,len(r['particles']),3):
            fit(*score.project(row,j,r,r['particles'][k:k+3]),10)
        compare(math.dist(r['shoulder'],r['elbow']),.62)
        compare(math.dist(r['elbow'],r['grip']),.68)
        compare(math.dist(r['grip'],r['pivot']),model.ARM*.26)
        compare(math.dist(r['pivot'],r['bulb']),model.ARM)
        compare(math.dist(r['nearest'],r['bulb']),model.BALL+r['gap'])
        assert r['gap']>=-1e-10
        assert 70<=r['remaining']<=r['trail']<=100
        if r['held']:
            assert r['local']==24 and r['touching'] and not r['events']
        if row['view']==14 and j==0:
            # Worst possible silhouette of the face vs. full mallet radius.
            x=score.project(row,j,r,r['face'])[0]
            edge=x-model.RADIUS*score.lens(14)[1]*score.SCALE
            assert edge-probes(row,j,r)[0][0]-model.BALL*score.SCALE>16
        if r['events']:
            assert set(r['events'])=={key for key,t in model.schedule(r['name']).items()
                                      if t==row['clock']}


def assess(row,i,trace,report):
    validate_pose(row)
    compare(trace['pose'],row)
    compare(trace['state'],expected(row,report))
    assert trace['frame']==i and trace['orientation'] in (-1,1) and trace['crates']==2
    compare(trace['seconds'],row['clock']/model.HZ)
    assert all(len(trace[k])==48 for k in ('pixels','safe','clear','left','right','top','bottom'))
    pixels,safe,clear=[trace[k] for k in ('pixels','safe','clear')]
    assert all(0<=c<=s<=p for c,s,p in zip(clear,safe,pixels))
    assert sum(pixels)==1080**2 and sum(safe)==1024*780 and sum(clear)==1024*780-2*240*155
    assert len(trace['probeTags'])==len(trace['probeRgb'])==10
    flags=[]
    panels=[]
    for j,r in enumerate(trace['state']):
        start=2+23*j
        base=score.BASE[j]
        v=row['view']
        def need(part,minimum,show=True):
            tag=start+part
            if not show:
                if pixels[tag]:
                    flags.append([i,j,'Unexpected surface',part,pixels[tag]])
                return
            if clear[tag]<minimum or clear[tag]!=pixels[tag]:
                flags.append([i,j,'Occlusion or area',part,minimum,clear[tag],pixels[tag]])
            if pixels[tag]:
                l,h,t,b=[trace[k][tag] for k in ('left','right','top','bottom')]
                if not (282<l<=h<1039 and base-185<=t<=b<=base+185
                        and pixels[tag]<=(h-l+1)*(b-t+1)):
                    flags.append([i,j,'Outside panel',part,l,h,t,b])
        k=row['clock']
        meter=v in (10,11,17,18)
        sound=13<=v<=16
        cues=score.sound_cues(r['name'])
        need(0,5500)
        need(1,9000)
        need(2,1000,r['flash']>0)
        need(3,1250)
        need(4,700)
        need(5,450)
        need(6,7000)
        need(7,1550)
        need(8,920)
        need(9,1150)
        need(10,3600)
        need(11,145)
        need(12,3100,meter)
        need(13,100,meter and r['trail']>r['remaining'])
        need(14,800,meter or sound)
        # Paper starts at the surface, potentially behind the spherical
        # head. Check its visible area after the first few display ticks.
        need(15,55 if 29<=k<=38 else 0,bool(r['particles']))
        need(16,71)
        need(17,83)
        need(18,165,sound and 'whoosh' in cues)
        need(19,165,sound and 'drum' in cues)
        need(20,60)
        need(21,110)
        need(22,0,False)
        markers=probes(row,j,r)
        for n,(part,rgb) in enumerate(((16,0xfff6df),(17,0xffce58),(8,0xfff6df),
                                       (11,0x65ffcf),(21,0x65ffcf))):
            index=5*j+n
            if trace['probeTags'][index]!=start+part or trace['probeRgb'][index]!=rgb:
                flags.append([i,j,'Marker missing or obscured',part])
            x,y=markers[n]
            idx=start+part
            if n in (0,1,4):
                mx=(trace['left'][idx]+trace['right'][idx]+1)*.5
                my=(trace['top'][idx]+trace['bottom'][idx]+1)*.5
                if abs(mx-x)>1.5 or abs(my-y)>1.5:
                    flags.append([i,j,'Marker shift',part,x,y,mx,my])
        def width(part,x0,x1):
            a=start+part
            if abs(trace['left'][a]-x0)>1.2 or abs(trace['right'][a]+1-x1)>1.2:
                flags.append([i,j,'HUD position',part,x0,x1])
        if meter:
            width(12,328,328+r['remaining']*2.4)
            if r['trail']>r['remaining']:
                width(13,328+r['remaining']*2.4,328+r['trail']*2.4)
        if sound:
            for n,label in ((18,'whoosh'),(19,'drum')):
                if label in cues:
                    center=315+cues[label]*5
                    radius=12 if k==cues[label] else 8
                    width(n,center-radius,center+radius)
        panels.append(dict(panel=j,name=r['name'],local=r['local'],events=r['events'],
                           markers=markers,soundPlan=cues,held=r['held'],gap=r['gap'],
                           remaining=r['remaining'],trail=r['trail'],pixels=clear[start:start+22]))
    return dict(frame=i,id=row['id'],view=v,tick=row['tick'],clock=row['clock'],panels=panels),flags


def comparisons(ids,trace,hashes,flags):
    assert len({r['orientation'] for r in trace})==1
    def states(i):
        return trace[ids[i,60]]['state']
    def pair(i,key):
        return [r[key] for r in states(i)]
    # Physical display samples, not narration endpoints. Even when a pair
    # is held, the dial and effects must continue to change.
    sweep={trace[n]['pose']['clock']:n for n in ids.values() if trace[n]['pose']['view']==18}
    assert set(sweep)==set(range(61))
    for t in range(60):
        if hashes[f'{sweep[t]:05}.png']==hashes[f'{sweep[t+1]:05}.png']:
            flags.append([t,t+1,'Frozen full comparison'])
    for j,name in enumerate(('bare','full')):
        run=[trace[sweep[t]]['state'][j] for t in range(61)]
        assert all(r['name']==name for r in run)
        events=[(key,t) for t,r in enumerate(run) for key in r['events']]
        assert sorted(events)==sorted(model.schedule(name).items())
        assert [t for t,r in enumerate(run) if r['touching']]==score.MODEL['touchTicks'][name]
        assert [t for t,r in enumerate(run) if r['held']]==(score.MODEL['held'] if j else [])
    compare(pair(8,'gap'),[0.,0.])
    compare(pair(10,'flash'),[0.,1.])
    compare(pair(14,'local'),[28,24])
    compare(pair(17,'local'),[29,25])
    compare(pair(20,'pitchDeg'),[0.,-6.])
    compare(pair(23,'center'),[[.23,1.16,0.]]*2)
    compare(pair(28,'center')[0],pair(28,'center')[1])
    compare(pair(28,'cameraOffset'),[[0.,0.,0.],[.003,-.001,0.]])
    compare(pair(32,'remaining'),[70,70])
    compare(pair(32,'trail'),[70.,100.])
    compare(pair(34,'trail'),[70.,85.])
    compare(pair(35,'trail'),[70.,70.])
    assert [len(p) for p in pair(37,'particles')]==[0,24]
    assert pair(40,'events')==[[],['whoosh']]
    assert 'drum' in pair(41,'events')[1]
    compare(pair(43,'touching'),[False,True])
    assert pair(45,'events')[0]==[e for e in pair(45,'events')[1] if e!='drum']
    assert pair(50,'events')==[['drum'],[]]
    compare(pair(50,'gap'),[.175150094]*2)
    return dict(comparedTicks=[0,60],extraHold=score.MODEL['held'],lateGap=pair(50,'gap'),
                missGap=pair(43,'gap'),planned={name:score.sound_cues(name) for name in model.CASES})
