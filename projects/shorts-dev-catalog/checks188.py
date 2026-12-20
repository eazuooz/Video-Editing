"""Check GPU surface tags, section-ray endpoints, parallax bars and magnifier."""
from functools import lru_cache
from math import isclose

import score188 as score
import window188 as model

SURFACES=('left','right','floor','ceiling','back','lamp','backrest','seat','base',
          'painted-backrest','painted-seat','painted-base','opaque')
GRID=tuple((x-95.875,55.875-y) for y in range(0,120,8) for x in range(0,200,8))


@lru_cache(None)
def reference():
    return model.report()


def expected(row):
    f=score.frame(row)
    x,y,_=model.eye(row['clock'])
    u=row['probe']
    hit=[0,0,-1]
    if score.plan(row):
        hit=model.sample(f['case'],f['eyeCm'],(u,0))['xyzCm']
    return dict(ex=x,ey=y,template=row['layout'],spot=u,
                hitX=hit[0],hitY=hit[1],hitZ=hit[2],
                light=f['lampCm'][0] if f else 0,
                chair=f['chairCm'][0] if f and f['chairCm'] else 0)


def surface(scene,clock,template,x,y):
    if scene==score.DARK:
        return 16
    q=model.sample(model.CASES[scene],model.eye(clock),(x,y),template)
    return 4+SURFACES.index(q['surface'])


@lru_cache(maxsize=256)
def grid(scene,clock,template):
    return tuple(surface(scene,clock,template,x,y) for x,y in GRID)


@lru_cache(None)
def lens_edge(t):
    # First lit column in the 700 px crop. The lens stays level with
    # the middle of the lamp and is only 1.8 cm tall on the pane.
    return next((i for i in range(700)
                 if surface(score.SOLID,t,0,t+(i-349.5)/100,0)==9),700)


def center(tr,k):
    n=tr['pixels'][k]
    return [round(tr[name][k]/n+.5,3) for name in ('sumX','sumY')] if n else None


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    for k,v in [('cx',0),('cz',0),('span',1.8),('elevation',90),('seconds',row['clock']/60)]:
        assert isclose(tr[k],v,abs_tol=.0001)
    for k,v in expected(row).items():
        assert isclose(tr['state'][k],v,abs_tol=.0002),(i,k,tr['state'][k],v)
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==128 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    def dot(k,target,lo,hi):
        point=center(tr,k)
        if not point or not lo<=pix[k]<=hi or max(abs(a-b) for a,b in zip(target,point))>.8:
            fail('Misplaced marker',k,pix[k],point,target)
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                              and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    if pix[0] or pix[2]<32000 or pix[3]<1400:
        fail('Uncovered field or missing train fixture',pix[:4])
    panels=score.panels(row)
    for j,(x,y,w,h,scene,layout,u,v,scale) in enumerate(panels):
        b=4 if j==0 else 32+16*(j-1)
        areas=pix[b:b+13]
        if sum(areas)!=w*h:
            fail('Wrong pane surface area',j,sum(areas),w*h)
        if j:
            if row['view'] in (1,12,18) and sum(areas[6:12])<120:
                fail('No chair in auxiliary pane',j)
            if row['view'] in (1,12) and j<=3:
                if sum(abs(a-b) for a,b in zip(areas,pix[b+48:b+61]))>w*.1:
                    fail('Repeated layout differs',j)
    if sum(pix[32:])!=sum(p[2]*p[3] for p in panels[1:]):
        fail('Stray auxiliary window')
    scene,t,layout=row['scene'],row['clock'],row['layout']
    predicted=grid(scene,t,layout)
    assert len(tr['grid'])==len(tr['rgb'])==len(predicted)==375
    wrong=[]
    for n,(want,got) in enumerate(zip(predicted,tr['grid'])):
        if want!=got:
            x,y=GRID[n]
            # At a shared edge GPU interpolation can choose either neighbor.
            if not any(surface(scene,t,layout,x+dx,y+dy)==got
                       for dx in (-.001,.001) for dy in (-.001,.001)):
                wrong.append([n,want,got])
    if wrong:
        fail('Ray mismatch at pane samples',len(wrong),wrong[:4])
    if scene!=score.DARK and len(set(tr['rgb']))<5:
        fail('Unlit pane or failed shading')
    view=row['view']
    f=score.frame(row)
    if scene in (score.FLAT,score.PAINT,score.SOLID) and layout==0:
        tag=9 if f['lampCenterVisible'] else 13 if scene==score.PAINT else 10
        if tr['centerTag']!=tag:
            fail('Main lamp center pixel',tr['centerTag'],tag)
        if view in (15,16):
            if tr['lensTag']!=32+tag-4:
                fail('Magnified edge',tr['lensTag'],tag)
            if abs((700-pix[37]/180)-lens_edge(t))>1:
                fail('Wrong lens scale or chair edge',700-pix[37]/180,lens_edge(t))
    diagram=score.plan(row)
    if diagram:
        eye,glass,hit=diagram
        dot(19,eye,975,1045)
        if view!=6 or row['id']==20 and row['tick']==60:
            dot(20,hit,295,335)
            if pix[18]<1200:
                fail('Missing sight line')
        if pix[21]<300 or pix[22]<5500:
            fail('Missing glass or room')
    if view==11 and pix[27]!=6*66**2:
        fail('Cube layout incomplete')
    if view==17:
        bars=[pix[k]/36 for k in (23,24)]
        if any(abs(width-f[key][0]*11)>.55 for width,key in zip(bars,('chairCm','lampCm'))):
            fail('Unequal parallax scales',bars)
    return dict(frame=i,id=row['id'],view=view,tick=row['tick'],clock=t,
                eye=model.eye(t),mainTags=pix[4:17],samples=len(predicted),mismatch=len(wrong),
                lampCenter=f['lampCenterVisible'] if f else None,centerTag=tr['centerTag'],
                lensTag=tr['lensTag'] if view in (15,16) else None,
                diagramEye=center(tr,19),diagramHit=center(tr,20)),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for i in (3,4,5,8,10,11,12,13,14,16,17,20,22,23,25,26,28,29,30,31,32,33,34,
              35,36,38,39,40,41,43,46,47,48,50,51,54,55,56):
        if image(i,0)==image(i,60):
            flags.append([i,'Missing change'])
    if at(9)['rgb']!=at(11)['rgb']:
        flags.append('The photo changed with the eye')
    walls=[at(i)['grid'][187] for i in (21,23,26,28,29)]
    if walls!=[9,4,5,6,7]:
        flags.append(['Center crossed wrong walls',walls])
    lamps=[at(i)['centerTag'] for i in (11,44,47,48,53)]
    lens=[at(i)['lensTag'] for i in (47,48)]
    if lamps!=[10,13,10,9,9] or lens!=[38,37]:
        flags.append(['Occlusion or reveal mismatch',lamps,lens])
    shifts=[at(53)['pixels'][k]/396 for k in (23,24)]
    if shifts!=[30,60]:
        flags.append(['Unexpected shift',shifts])
    return dict(mainSamples=len(trace)*375,photoHeld=at(9)['rgb']==at(11)['rgb'],
                centerTags=walls,lampTags=lamps,lensTags=lens,projectedShiftsCm=shifts,
                lensEdgePx=[700-at(i)['pixels'][37]/180 for i in (47,48)],
                layoutWindows=len(score.panels(at(38)['pose']))-1)
