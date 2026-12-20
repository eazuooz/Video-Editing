"""Compare readback masks against the independent 60 Hz courtyard geometry."""
from functools import lru_cache
from math import atan2, degrees, dist, isclose

import bell192 as model
import score192 as score


@lru_cache(None)
def reference():
    return model.report()


def expected(r):
    f=score.frame(r)
    x,z=f['posCm']
    rig=f['camera']
    focus=(None,'A','B').index(f['focus'])
    marker=score.badge(r,f)
    bx,by=0,0
    if marker:
        bx,by=model.project(rig,f['cue']['atCm'])
        by-=16
    return dict(focus=focus,input=score.INPUTS.index(f['key']),marker=marker,
                reach=int(bool(f['cue'] and f['cue']['inReach'])),x=x,z=z,
                yaw=f['yaw'],cam=rig['yaw'],eyeX=rig['eyeCm'][0],eyeZ=rig['eyeCm'][2],
                rangeA=f['distancesCm']['A'],rangeB=f['distancesCm']['B'],
                badgeX=bx,badgeY=by)


def heading_triangle(f):
    x,z=f['posCm']
    dx,dz=f['forward']
    chase=abs(f['camera']['yaw']-f['yaw'])<1
    a,b,w=(109,140,19) if chase else (32,56,13)
    return [model.project(f['camera'],(x+dx*d+dz*r,2,z+dz*d-dx*r))
            for d,r in ((b,0),(a,-w),(a,w))]


def center(tr,k):
    n=tr['pixels'][k]
    return [round(tr[name][k]/n+.5,3) for name in ('sumX','sumY')] if n else None


def color(row,marker):
    if not marker:
        return [0,0,0]
    if row['mark']!=2:
        return [255,247,221]
    return [255,189,53] if marker==12 else [87,242,223]


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    e=expected(row)
    for k,v in [('cx',e['eyeX']),('cz',e['eyeZ']),('span',model.FOCAL),
                ('elevation',degrees(atan2(model.RISE,model.BACK))),('seconds',row['clock']/60)]:
        assert isclose(tr[k],v,abs_tol=.0003),(i,k,v,tr[k])
    for k,v in e.items():
        assert isclose(tr['state'][k],v,abs_tol=.0004),(i,k,v,tr['state'][k])
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==35 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    def dot(k,target,lo,hi):
        point=center(tr,k)
        if not point or not lo<=pix[k]<=hi or dist(target,point)>.85:
            fail('Missing or displaced mark',k,target,point,pix[k])
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                              and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    if pix[0] or pix[1]<500000 or pix[3]<16:
        fail('Missing floor or parcel',pix[:4])
    f=score.frame(row)
    def body(k,name,n):
        a,b,c,d=f['boxes'][name]
        if (pix[k]<n or tr['left'][k]<a-1 or tr['top'][k]<b-1 or
                tr['right'][k]>c+1 or tr['bottom'][k]>d+1):
            fail('Body missing or outside projected box',k,name,pix[k])
    body(4,'A',1450)
    body(5,'B',1450)
    body(7,'player',350)
    body(3,'player',16)
    triangle=heading_triangle(f)
    dot(10,[sum(v)/3 for v in zip(*triangle)],160,510)
    if pix[8]+pix[9]<35:
        fail('Robot limbs lost')
    if min(f['marginPx'].values())<24 or f['clearPx']<23 or f['bellGapPx']<150:
        fail('Framing lost')
    for rect in [score.PAD,score.HIGH if row['run']>=4 else score.LOW]:
        if any(model._gap(box,rect)<20 for box in f['boxes'].values()):
            fail('Map or pad covers a subject')
    marker=e['marker']
    if [k for k in (11,12,13) if pix[k]]!=([marker] if marker else []):
        fail('Wrong focus cue',pix[11:14],marker)
    if marker:
        dot(marker,(e['badgeX'],e['badgeY']),880,1120)
        dot(24,score.map_point(row,*model.BELLS[f['focus']]),640,710)
    elif pix[24] or pix[14]:
        fail('Marker visible when suppressed')
    sums=[tr[k] for k in ('red','green','blue')]
    if any(abs(a-b*sum(pix[11:14]))>sum(pix[11:14]) for a,b in zip(sums,color(row,marker))):
        fail('Wrong marker color',sums)
    x,y=score.map_point(row,*f['posCm'])
    dot(20,(x,y),298,326)
    for j,point in enumerate(model.BELLS.values()):
        dot(22+j,score.map_point(row,*point),426,470)
    # The arrow points along the body's actual yaw, including while backing up.
    q=center(tr,21)
    dx,dz=f['forward']
    if (not q or pix[21]<155 or abs((q[0]-x)*dz+(q[1]-y)*dx)>1
            or (q[0]-x)*dx-(q[1]-y)*dz<13):
        fail('Small map heading',x,y,q)
    if row['run'] in (1,2) and row['clock']>=30 and pix[19]<400:
        fail('Walking path lost')
    key=25+e['input'] if e['input'] else 30
    if [k for k in range(26,31) if pix[k]]!=[key] or pix[key]<485 or pix[25]<30000:
        fail('Input display',key,pix[25:31])
    if e['input']:
        tip=center(tr,key)
        vx,vy=[(1,0),(-1,0),(0,-1),(0,1)][e['input']-1]
        if not tip or (tip[0]-803)*vx+(tip[1]-224)*vy<2:
            fail('Input arrow reversed')
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],clock=row['clock'],
                posCm=f['posCm'],focus=f['focus'],key=f['key'],degrees=f['yaw'],
                mark=marker,markerPx=center(tr,marker) if marker else None,
                mapPx=center(tr,20),safePx=min(f['marginPx'].values()),
                playerGapPx=f['clearPx'],trailPx=pix[19],inReach=bool(e['reach'])),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for i in (4,5,8,10,11,14,15,19,20,22,24,25,26,28,29,30,31,32,33,34,35,40,41,
              42,43,44,46,49,50,51,52,53,54,55,56):
        if image(i,0)==image(i,60):
            flags.append([i,'Missing change'])
    if image(37,0)!=image(37,60) or at(37,0)['state']['focus']==at(37)['state']['focus']:
        flags.append('The no-marker control revealed the target switch')
    if image(46,0)==image(46,60) or at(46,0)['state']['cam']!=at(46)['state']['cam']:
        flags.append('Marker should change before the camera')
    def values(cues,key):
        return [round(at(i)['state'][key],3) for i in cues]
    distances=values((22,26,29,30,32),'rangeA')
    turns=values((15,18,19,20),'cam')
    cues=values((37,40,45,46,48,49),'marker')
    reach=values((52,53),'reach')
    if distances!=[424.264,300,300,200,400] or turns!=[90,0,45,90]:
        flags.append(['Wrong travel or turn',distances,turns])
    if cues!=[0,11,12,13,12,13] or reach!=[0,1]:
        flags.append(['Wrong cue status',cues,reach])
    return dict(distanceAcm=distances,angles=turns,markerSequence=cues,rangeGate=reach,
                noMarkerHeld=image(37,0)==image(37,60),markerSwitch=image(46,0)!=image(46,60),
                visibleParcels=min(r['pixels'][3] for r in trace))
