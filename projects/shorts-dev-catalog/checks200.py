"""Readback tests for the postcard. All screen coordinates are top-left pixel centers."""
from functools import lru_cache
from math import dist,isclose,radians

import card200 as model
import score200 as score


@lru_cache(None)
def reference():
    return model.report()


def expected(r):
    f=score.frame(r)
    parts=model.pieces(f['phase'])
    s=dict(parts=len(parts),faces=sum(len(model.faces(p)) for _,p in parts),
           barPieces=0,open=0,mode=0,eye=0,nearCenter=0,farCenter=0,
           depth0=0,depth1=0,width0=0,width1=0,volume=0,support=0,wall=0,
           y=0,z=0,turn=0)
    if f['case']=='perspective':
        a,b=f['projectedCentersCm']
        s.update(eye=f['eyeX'],nearCenter=a,farCenter=b)
    for kind,part in parts:
        if kind not in ('stone','bridge'):
            continue
        vertices=model.vertices(part)
        def width(z):
            xs=[x for x,_,d in vertices if d==z]
            return max(xs)-min(xs)
        a,b=f.get('sampleDepthsCm',(model.NEAR,model.FAR))
        s.update(volume=model.volume(part),depth0=a,depth1=b,width0=width(a),width1=width(b))
    if 'ball' in f:
        ball=f['ball']
        _,y,z=ball['xyzCm']
        s.update(barPieces=f['barPieces'],open=int(f['openCenter']),support=f['deckEndCm'],
                 wall=model._track(f['phase'])[1] or 0,y=y,z=z,turn=radians(ball['rotationDeg']),
                 mode=('', 'ready','rolling','falling','caught','blocked','across').index(ball['status']))
    return s


def front(open_center):
    return [1]*5+([1,0,0,0,1] if open_center else [1]*5)+[1]*5


def center(tr,k):
    n=tr['pixels'][k]
    return [round(tr[a][k]/n+.5,3) for a in ('sumX','sumY')] if n else None


def assess(r,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==r and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    e=expected(r)
    for k,v in dict(cx=0,cz=0,span=1080,elevation=90,seconds=r['clock']/60).items():
        assert isclose(tr[k],v,abs_tol=.0001),(i,k,tr[k],v)
    for k,v in e.items():
        assert isclose(tr['state'][k],v,abs_tol=.0001),(i,k,tr['state'][k],v)
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==35 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    def need(tag,lo,hi=1080**2):
        if not lo<=pix[tag]<=hi:
            fail('Surface area',tag,pix[tag],lo,hi)
    def dot(tag,target,n,maximum):
        p=center(tr,tag)
        if not p or dist(target,p)>1 or not n<=pix[tag]<=maximum:
            fail('Displaced or missing marker',tag,target,p,pix[tag])
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                              and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    need(0,0,0)
    need(1,300000)
    need(2,180000)
    need(3,300)
    cam=r['cam']
    if cam==0:
        need(11,1300)
        need(12,4000)
        dot(14,(190,749+1.8*e['eye']),1200,1400)
        need(20,18900,19500)
        need(21,40000,60000)
        for k,x,y in ((22,e['nearCenter'],253),(23,e['farCenter'],517)):
            dot(k,(620+7.5*x,y),500,550)
    elif cam in (1,2):
        if r['view']==4:
            need(4,45000)
            if r['id']!=12 or r['tick']==60:
                need(16,45000)
                if tr['right'][4]>=tr['left'][16]:
                    fail('Original covered by copy')
            if r['id']==14:
                need(17,2500)
        else:
            need(4,115000)
            need(11,1400)
            if r['id']>=18:
                need(12,4500)
            if r['id']>=16:
                need(13,600)
            dot(14,score.project(cam,0,0,0),800,930)
            if cam==2:
                for k,z in ((11,100),(12,300)):
                    y=score.project(cam,0,0,z)[1]
                    if not pix[k] or abs(center(tr,k)[1]-y)>1:
                        fail('Depth cue misplaced',k,y)
    elif cam==3:
        if tr['front']!=front(e['open']):
            fail('Top, middle or bottom of bars changed',tr['front'])
        need(8,39000,47500) if e['open'] else need(8,65000,76500)
        need(19,70000)
        if r['id']>=34:
            need(11,16000)
    else:
        need(5,35000)
        need(6,35000)
        need(7,2000)
        need(8,2200)
        if r['run']==model.CASES.index('flat'):
            need(18,4500)
        else:
            need(18,0,0)
        if e['volume']:
            need(9,65000)
            if not (abs(tr['left'][9]-tr['right'][5]-1)<=1 and
                    abs(tr['left'][6]-tr['right'][9]-1)<=1):
                fail('Unconnected bank edges')
        else:
            need(9,0,0)
        dot(10,score.project(cam,500,e['y'],e['z']),1370,1510)
    if cam<4:
        need(10,0,0)
    f=score.frame(r)
    return dict(frame=i,id=r['id'],view=r['view'],tick=r['tick'],clock=r['clock'],
                case=f['case'],phase=f['phase'],viewCode=cam,cm3=e['volume'],
                barSamples=tr['front'],barPx=pix[8],bridgePx=pix[9],marblePx=pix[10],
                marbleCenter=center(tr,10),supportCm=e['support'],
                marble=f.get('ball'),centerOffsetCm=f.get('separationCm')),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    def values(cues,key):
        return [at(i)['state'][key] for i in cues]
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for i in (3,4,5,6,7,8,10,11,12,15,16,17,18,23,24,29,30,31,35,36,
              41,42,43,44,46,47,50,51,52,53,55,56):
        if image(i,0)==image(i):
            flags.append([i,'Missing change'])
    if image(5)!=image(6,0) or image(35)!=image(36) or image(47)!=image(48):
        flags.append('Identical controls changed')
    volumes=values((22,23,24,26),'volume')
    widths=values((26,),'width0')+values((26,),'width1')
    stone=[at(i)['pixels'][4] for i in (22,23,24)]
    if (volumes!=[928000,640000,400000,400000] or widths!=[100,300]
            or not stone[0]>stone[1]>stone[2]):
        flags.append(['Wrong cut',volumes,widths,stone])
    if at(35,0)['front']!=front(False) or at(35)['front']!=front(True):
        flags.append('Missed the opening')
    order=values((42,43,46,47),'volume')
    ends=values((11,31,41,44,53,55,56),'z')
    status=values((11,31,41,44,53,55,56),'mode')
    if (order!=[400000,0,0,400000] or ends!=[160,185,160,160,350,160,350]
            or status!=[4,5,4,4,6,4,6]):
        flags.append(['Unexpected results',order,ends,status])
    return dict(cutVolumesCm3=volumes,widthsCm=widths,stonePx=stone,orderCm3=order,
                endZcm=ends,outcomeCodes=status,barSamples=at(35)['front'],
                fewestMarblePixels=min(r['pixels'][10] for r in trace if r['pose']['cam']>=4),
                fewestParcelPixels=min(r['pixels'][3] for r in trace))
