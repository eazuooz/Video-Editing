"""Check pose, depth, color and top owner against independently composed cells."""
from functools import lru_cache
from math import dist,isclose

import band204 as model
import score204 as score


@lru_cache(None)
def reference():
    return model.report()


def expected(r):
    f=score.frame(r)
    layers=f['layers']
    def part(name):
        return model.ORDER.index(name)+1
    a,b=score.board(r)
    ax,ay=f['armEnd']
    cx,cy=f['cuff'] or (-1,-1)
    return dict(plates=len(layers),order=int(''.join(str(part(q['part'])) for q in layers)),
                index=f['index'],coatIndex=next((q['index'] for q in layers if q['part']=='front'),-1),
                cells=f['occupied'],shin=part(f['probes']['shin']),chest=part(f['probes']['chest']),
                armX=ax,armY=ay,cuffX=cx,cuffY=cy,strike=int(f['strike']),
                contact=int(f['contact']),top=a,lower=b)


def samples(f):
    colors,owners=model.compose(f['layers'])
    return [((3+o)<<24)|c if c else 0 for c,o in zip(colors,owners)]


def center(tr,k):
    n=tr['pixels'][k]
    return [round(tr[s][k]/n+.5,3) for s in ('sumX','sumY')] if n else None


def assess(r,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==r and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    for k,v in dict(cx=0,cz=0,span=1080,elevation=90,seconds=r['clock']/60).items():
        assert isclose(tr[k],v,abs_tol=.0001),(i,k,tr[k],v)
    f=score.frame(r)
    state=expected(r)
    assert tr['state']==state,(i,tr['state'],state)
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==35 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    def need(tag,lo,hi=1080**2):
        if not lo<=pix[tag]<=hi:
            fail('Surface area',tag,pix[tag],lo,hi)
    def dot(k,target,lo,hi):
        p=center(tr,k)
        if not p or dist(target,p)>1 or not lo<=pix[k]<=hi:
            fail('Displaced or missing mark',k,p,target,pix[k])
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                              and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    need(0,0,0)
    need(1,350000)
    need(2,85000)
    need(3,300)
    origin,step=score.grid(r)
    v=r['view']
    if r['spread']==0:
        want=samples(f)
        if len(tr['cells'])!=1024:
            fail('Missing 32 x 32 capture')
        else:
            wrong=[j for j,x in enumerate(want) if tr['cells'][j]!=x]
            if wrong:
                fail('Wrong top color or owner',len(wrong),wrong[:8])
        for j,name in enumerate(model.ORDER,4):
            area=f['visible'][name]*step**2
            need(j,max(0,area-(1350 if r['mark'] else 0)),area)
    else:
        if tr['cells']:
            fail('Oblique plates do not share a sample grid')
        need(5,6000)
        need(7,2000)
        if r['spread']==100:
            for tag in range(4,8):
                need(tag,1800)
                if tag<7 and tr['right'][tag]>=tr['left'][tag+1]:
                    fail('Unseparated plates',tag)
    if v in (4,5):
        need(15,200)
        need(8,0,0)
    else:
        need(8,8500)
        dot(9,(84 if step==18 else 193,423+78*f['index']),1190,1300)
        if f['contact']:
            need(11,40)
    def point(xy):
        return score.project(r,0,xy[0]+.5,xy[1]+.5)
    if r['mark']==1:
        dot(12,point(f['armEnd']),400,515)
        dot(14,point(f['cuff']),180,515)
        if f['cuffError']:
            need(13,1580)
        else:
            need(13,0,0)
    if r['mark'] in (2,4):
        dot(12,point(model.PROBES['shin']),470,575)
    if r['mark'] in (3,4):
        dot(14,point(model.PROBES['chest']),470,575)
    if v==15:
        need(16,73000,79500)
        dot(18,(709+60*r['hat'],286+52*r['coat']),810,915)
    if v in (16,17):
        for k,count in enumerate(score.board(r),16):
            n=(14 if v==16 else 48)**2*count
            need(k,n,n)
    return dict(frame=i,id=r['id'],view=v,tick=r['tick'],clock=r['clock'],case=f['case'],
                order=[a['part'] for a in f['layers']],poseNumbers=[a['index']+1 for a in f['layers']],
                layerPixels=pix[4:8],cellsRead=len(tr['cells']),spread=r['spread'],
                bareArm=f['bareArm'],gap=f['cuffError'],probes=f['probes'],
                board=list(score.board(r)),focus=[center(tr,k) for k in (12,14)]),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for i in (4,7,8,10,12,13,14,16,17,19,23,28,30,31,32,35,37,39,43,45,46,
              48,49,52,53,54,55,56):
        if image(i,0)==image(i):
            flags.append([i,'Missing change'])
    if image(14)!=image(15) or image(33)!=image(38):
        flags.append('Same-pose reference changed')
    def changed(i):
        return sum(a!=b for a,b in zip(at(i,0)['cells'],at(i)['cells']))
    swaps=[changed(i) for i in (10,19)]
    if swaps!=[52,131]:
        flags.append(['Unexpected number of changed cells',swaps])
    def read(i,key):
        x,y=model.PROBES[key]
        a=at(i)['cells']
        return (a[32*y+x]>>24)-3 if len(a)==1024 else None
    order=[read(35,'shin'),read(37,'shin'),read(39,'chest'),read(43,'chest')]
    if order!=[1,2,2,3]:
        flags.append(['Layer order did not change the intended cells',order])
    return dict(swapHatAndCoatCells=swaps,probeOwners=order,layerNames=list(model.ORDER),
                frontGrids=sum(len(tr['cells'])==1024 for tr in trace),
                obliqueViews=sum(tr['pose']['spread']>0 for tr in trace),
                fewestParcelPixels=min(tr['pixels'][3] for tr in trace))
