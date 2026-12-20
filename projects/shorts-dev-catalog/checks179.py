"""Independent XPBD state, 3D projection, visible meter and shot comparisons."""
from functools import lru_cache
from math import isclose
import net179 as model
import score179 as score

expected=score.expected


@lru_cache(None)
def reference():
    return model.report()


def center(tr,tag):
    n=tr['pixels'][tag]
    return [round(tr[k][tag]/n+.5,3) for k in ('sumX','sumY')] if n else None


def read_state(row,state,second):
    target=expected(row,second)
    for k in ('points','ball','velocity','wear'):
        assert len(state[k])==len(target[k])
        assert all(abs(a-b)<.00001 for a,b in zip(state[k],target[k])),(k,row)
    for k in ('depth','length'):
        assert abs(state[k]-target[k])<.00001
    for k in ('cuts','contact','clear','returned'):
        assert state[k]==target[k],(k,row)
    return target


def bars(row,s):
    length=round(2400*s['length']) if row['mode']==score.TUG else 0
    depth=round(3000*s['depth']) if row['view'] in (10,11) else 0
    wear=round(300*min(1,max(s['wear']))) if 12<=row['view']<=17 else 0
    return [length,depth,wear]


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    for k,v in [('cx',0),('cz',0),('span',1080/660),('elevation',90),('seconds',row['clock']/60)]:
        assert isclose(tr[k],v,abs_tol=.0001)
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==35 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*args):
        flags.append([i,label,*args])
    def point(k,xy,lo,hi):
        actual=center(tr,k)
        if not lo<=pix[k]<=hi or not actual or max(abs(a-b) for a,b in zip(actual,xy))>.75:
            fail('Marker occluded or shifted',k,actual,xy,pix[k])
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                            and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside phone area',k,n-safe[k])
    if pix[0] or pix[3]<2000 or pix[4]<550:
        fail('Room, support or frame hidden',pix[:5])
    s=read_state(row,tr['state'],False)
    split=row['mode']==score.SPLIT
    def ball(state,second):
        k=25 if second else 9
        xy=score.project(row,state['ball'],second)
        point(k,xy,230,275)
        arrow=center(tr,k+1)
        if pix[k-1]<(1900 if split else 6000) or not arrow or pix[k+1]<690:
            fail('Ball or motion arrow hidden',k)
        elif (not 4<(arrow[0]-xy[0])*(1 if state['velocity'][2]>0 else -1)<11 or
              abs(arrow[1]-xy[1]+.115*score.camera(row,second)[2]+35)>1):
            fail('Wrong direction or arrow position',k,xy,arrow)
    if row['show']:
        ball(s,False)
    elif any(pix[8:11]):
        fail('Unexpected ball')
    if split:
        alt=read_state(row,tr['second'],True)
        ball(alt,True)
        if pix[27]<250:
            fail('Lower net missing')
    elif any(pix[24:28]):
        fail('Unexpected comparison panel')
    cloth=row['mode']==score.CLOTH and row['stage']>=1
    if (pix[11]<70000 if cloth else pix[11]!=0):
        fail('Cloth surface',pix[11])
    if row['mode']==score.BUILD:
        stage=row['stage']
        if stage>=2:
            if pix[5]<9500 or pix[6]<3150:
                fail('Pin grid or free nodes missing')
        elif pix[5] or pix[6]:
            fail('Nodes before assembly')
        if bool(pix[7])!=(stage==5):
            fail('Cord assembly order')
    elif not cloth and pix[7]<300:
        fail('Live mesh missing')
    if cloth and row['stage']==2 and any(pix[5:8]):
        fail('Knot or wire layer still visible')
    if row['mode']==score.TUG:
        if pix[12]<800:
            fail('Measured cord hidden',pix[12])
        for k in (13,14):
            j=(k+1)*3
            point(k,score.project(row,s['points'][j:j+3]),565,635)
    elif any(pix[12:15]):
        fail('Unexpected tug')
    lengths=bars(row,s)
    if [pix[16],pix[18],pix[19]]!=[n*w for n,w in zip(lengths,(22,22,36))]:
        fail('Displayed length, depth or wear',lengths,[pix[16],pix[18],pix[19]])
    if 12<=row['view']<=17:
        if pix[20]<18000 or pix[21]<3000 or pix[22]!=len(s['cuts'])*26*16:
            fail('Front diagram or broken cord count',pix[20:23])
    elif any(pix[20:23]):
        fail('Unexpected diagram')
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],clock=row['clock'],
                trial=model.CASES[row['trial']],shot=row['shot'],gaugePixels=lengths,
                ball=center(tr,9),secondBall=center(tr,25),centerMetres=s['ball'],
                velocity=s['velocity'],depthMm=1000*s['depth'],returnStep=s['returned'],
                clearStep=s['clear'],cuts=s['cuts'],wear=max(s['wear'])),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Camera orientation changed')
    for i in (3,4,5,6,8,17,21,24,25,26,30,32,33,34,35,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56):
        if image(i,0)==image(i):
            flags.append([i,'Missing change'])
    for group in ((18,19,20),(21,22,23),(26,27,28,29)):
        if len({image(i) for i in group})!=1:
            flags.append(['Held geometry changed',list(group)])
    tug=[at(i)['pixels'][16]/22 for i in (19,23,24,25,26)]
    depths=[at(i)['pixels'][18]/22 for i in (32,34)]
    if tug[:2]!=[432,576] or not tug[1]>tug[2]>tug[3]>tug[4]>432 or not depths[1]>depths[0]:
        flags.append(['Rulers',tug,depths])
    q=at(43)['state']
    if not (len(q['cuts'])==4 and q['velocity'][2]<0 and q['clear']==-1 and at(44)['state']['returned']==90):
        flags.append('Tear is distinct from passage')
    pair=at(56)
    if (pair['state']['clear']!=23 or pair['second']['clear']!=-1 or
        pair['second']['cuts'] or pair['second']['velocity'][2]>=0 or at(53)['state']['returned']!=58):
        flags.append('Same speed, different history')
    return dict(rulerWidths=tug,depthBars=depths,
                maxWear=[round(max(at(i)['state']['wear']),5) for i in (39,41,43,47,53)],
                brokenCounts=[len(at(i)['state']['cuts']) for i in (39,41,43,47,53)],
                tornReturn=q['velocity'][2],clearStep=pair['state']['clear'],
                sameSpeedCenters=[center(pair,k) for k in (9,25)])
