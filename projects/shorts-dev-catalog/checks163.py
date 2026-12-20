"""Measure the two bodies, controls, ripple annuli and timers from native pixel IDs."""
from math import isclose
import borrow163 as model
import score163 as score

expected=score.expected
BUTTON=(0xffc367,0xb0cf65,0x58edcf)


def assess(row,i,tr,report_model):
    assert report_model==model.report() and tr['pose']==row and tr['frame']==i
    assert tr['orientation'] in (-1,1) and tr['parcels']==1 and tr['states']==expected(row)
    assert all(isclose(tr[k],v,abs_tol=.0001) for k,v in
               [('cx',2.65),('cz',5/6),('span',9),('elevation',36.869898),('seconds',row['clock']/60)])
    pix,safe=tr['pixels'],tr['safe']
    assert len(pix)==len(safe)==26 and sum(pix)==1080**2 and sum(safe)==1024*780
    assert all(0<=a<=b for a,b in zip(safe,pix))
    issues=[]
    def fail(msg,*vals):
        issues.append([i,msg,*vals])
    for k,n in enumerate(pix):
        if n and k>=2 and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Unsafe or cropped tag',k)
    if pix[0] or pix[5]<2000:
        fail('Deck or equipment crate missing')
    def center(tag):
        a,b=(tr[k][tag]/max(1,pix[tag])+.5 for k in ('sumX','sumY'))
        return [round(a,3),round(b,3)]
    lanes=[]
    for j,f in enumerate(score.pair(row)):
        k=6+10*j
        y=420+360*j
        turtle=f['actor']=='turtle'
        x=222+1.2*f['xCm']
        eye=center(k+3)
        marker=center(k+7)
        target=[x+(64.8 if turtle else 50.4),y-.96*f['yCm']-(47.04 if turtle else 84.48)]
        if max(abs(a-b) for a,b in zip(eye,target))>.65:
            fail('Eye position or orientation',j,eye,target)
        if max(abs(a-b) for a,b in zip(marker,(x,y+89)))>.6:
            fail('Ruler marker',j,marker)
        if any(pix[k+b]<n for b,n in enumerate((2600,1100,250,238,80))):
            fail('Body, head, limb, eye or mouth hidden',j,pix[k:k+5])
        if not 225<=pix[k+3]<=298 or pix[k+7]!=336:
            fail('Incomplete eye or pointer',j)
        if not 330<=pix[k+6]<=510:
            fail('Ruler ticks',j)
        if (pix[k+5]<1200 if f['ripple'] else pix[k+5]!=0):
            fail('Wrong ripple visibility',j,pix[k+5])
        values={0:[3,3,3],150:[2,3,3],600:[2,2,2]}
        if tr['floor'][3*j:3*j+3]!=values[f['waterEndCm']]:
            fail('Water boundary',j,tr['floor'])
        if row['view'] in (9,10):
            for offset,t in enumerate((f['modeLeft'],f['actionLeft']*2)):
                observed=pix[k+8+offset]
                if observed!=16*round(4*t/3):
                    fail('Timer width',j,offset,t,observed)
        else:
            if tr['button'][j]!=BUTTON[score.SLOTS.index(f['slot'])] or pix[k+8]<1650 or pix[k+9]:
                fail('Visible action button',j,tr['button'][j])
        lanes.append(dict(eye=eye,pointer=marker,ripplePixels=pix[k+5],
                          wingPixels=pix[k+2],controlPixels=pix[k+8:k+10],
                          xCm=round((marker[0]-222)/1.2),
                          heightCm=round((y-eye[1]-(47.04 if turtle else 84.48))/.96)))
    return dict(frame=i,id=row['id'],view=row['view'],tick=row['tick'],states=tr['states'],lanes=lanes),issues


def comparisons(ids,trace,hashes,flags):
    def read(i,t=60):
        return trace[ids[i,t]]
    def photo(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    if len({t['orientation'] for t in trace})!=1:
        flags.append('Axis calibration changed')
    for i in (5,8,13,14,17,20,22,23,29,32,38,41,44,47,48,52,53,56):
        if photo(i,0)==photo(i):
            flags.append([i,'Static comparison'])
    for j in (0,1):
        if len({read(i)['pixels'][8+j*10] for i in (45,46,47,48)})<2:
            flags.append([j,'Limb did not change pose'])
    def measure(i):
        tr=read(i)
        lanes=assess(tr['pose'],tr['frame'],tr,model.report())[0]['lanes']
        return [[lane['xCm'],lane['heightCm']] for lane in lanes]
    return dict(signalOnly=measure(14),withPaddles=measure(17),dry=measure(20),
                bank=measure(23),latePress=measure(32),ownAction=measure(47),
                landing=measure(48),neverBorrowed=measure(52),
                restoreButtons=[read(k)['button'] for k in (43,44)])
