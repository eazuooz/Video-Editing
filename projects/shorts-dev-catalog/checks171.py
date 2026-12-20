"""Native light-gate masks, detector readings and equal-clock controls."""
from functools import lru_cache
from math import isclose
import dodge171 as model
import score171 as score

expected=score.expected
COLORS={14:0xffbc39,15:0x5bf4c4,19:0x3e5466}


@lru_cache(None)
def reference():
    return model.report()


def tape(row):
    d=row['dodge']
    def tag(t):
        if d<0 or row['clock']<d or not 0<=t-d<model.PROTECT:
            return 19
        return 14 if t-d<model.BONUS else 15
    return [tag(t) for t in range(55,75)]


def center(tr,tag):
    if tr['pixels'][tag]:
        return [round(tr[k][tag]/tr['pixels'][tag]+.5,3) for k in ('sumX','sumY')]
    return None


def assess(row,i,tr,report_model):
    assert tr['frame']==i and tr['pose']==row and report_model==reference()
    assert tr['parcels']==1 and tr['orientation'] in (-1,1)
    for k,v in [('cx',0),('cz',-1.5),('span',1080/112),('elevation',53.130102),('seconds',row['clock']/60)]:
        assert isclose(tr[k],v,abs_tol=.0001)
    s=expected(row)
    assert tr['state']==s
    f=score.frame(row)
    pix,safe=tr['pixels'],tr['safe']
    assert all(len(tr[k])==25 for k in ('pixels','safe','left','right','top','bottom','sumX','sumY'))
    assert sum(pix)==1080**2 and sum(safe)==1024*780 and all(0<=a<=b for a,b in zip(safe,pix))
    flags=[]
    def fail(label,*parts):
        flags.append([i,label,*parts])
    def point(k,xy,lo,hi):
        actual=center(tr,k)
        if not lo<=pix[k]<=hi or not actual or max(abs(a-b) for a,b in zip(actual,xy))>.7:
            fail('Marker shifted or occluded',k,pix[k],actual,xy)
    for k,n in enumerate(pix):
        if k>=2 and n and (safe[k]!=n or not (28<=tr['left'][k]<=tr['right'][k]<1052
                                            and 150<=tr['top'][k]<=tr['bottom'][k]<930)):
            fail('Outside the review area',k,n-safe[k])
    if pix[0] or pix[2]<1500 or pix[3]<2000 or pix[4]<1500 or pix[6]<3000 or pix[7]<600:
        fail('Deck, equipment, hub, marble or rim hidden',pix[:8])
    if row['light']:
        if pix[5]<12000:
            fail('Light ring hidden',pix[5])
        point(24,score.project(*f['ringCm']),180,215)
    elif pix[5] or pix[24]:
        fail('Unexpected hazard')
    # The outgoing pulse covers the center only at the instant of release.
    if s['firedAt']!=row['clock']:
        point(8,score.project(*f['beaconCm']),270,315)
    if s['pulse']:
        point(23,score.project(*f['pulseCm']),410,460)
        if row['clock']-s['firedAt']>=2 and pix[17]<340:
            fail('Return pulse hidden',pix[17])
    elif pix[17] or pix[23]:
        fail('Return pulse without a valid press')
    on=s['replyLeft']>0
    point(10 if on else 11,(290,225),2380,2520)
    if pix[11 if on else 10] or pix[18]!=s['replyLeft']*8*10:
        fail('Counter lamp and expiry bar disagree',pix[10],pix[11],pix[18])
    if s['attackPress']:
        point(12,(655,225),2380,2520)
    elif pix[12]:
        fail('Unexpected attack')
    cells=tape(row)
    if tr['cells']!=cells or tr['colors']!=[COLORS[v] for v in cells]:
        fail('Timer cell IDs or colors',tr['cells'],tr['colors'])
    for k in COLORS:
        if pix[k]!=cells.count(k)*34*28:
            fail('Timer block area',k,pix[k])
    if 55<=row['clock']<=74:
        point(16,(score.cell(row['clock']),900),408,408)
    elif pix[16]:
        fail('Cursor outside the displayed time range')
    if row['inset']:
        if pix[20]<35000 or pix[22]<3600:
            fail('Missing inset or body edge')
        point(21,(130+.6*s['gapMm'],612),750,810)
    elif any(pix[20:23]):
        fail('Unexpected inset')
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],clock=row['clock'],
                case=f['case'],marble=center(tr,8),ring=center(tr,24),pulse=center(tr,23),
                gapMm=s['gapMm'] if row['light'] else None,inset=center(tr,21),
                lamp=bool(pix[10]),press=bool(pix[12]),barTicks=pix[18]/80,
                cursor=center(tr,16),halo=s['halo'],blocked=s['blocked']),flags


def comparisons(ids,trace,hashes,flags):
    def at(i,t=60):
        return trace[ids[i,t]]
    def image(i,t=60):
        return hashes[f'{ids[i,t]:05}.png']
    def clock(i,t):
        return next(r for r in trace if r['pose']['id']==i and r['pose']['clock']==t)
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    for group in ((3,36),(5,38),(45,46),(51,52),(32,53,54)):
        if len({image(i) for i in group})!=1:
            flags.append(['Same pose changed',list(group)])
    for i in (3,5,6,8,11,14,23,25,28,29,34,36,37,38,40,41,45,48,50,53):
        if image(i,0)==image(i):
            flags.append([i,'Missing motion'])
    pair=[at(53,t) for t in (29,30)]
    rings=[center(r,24) for r in pair]
    cells=[r['cells'][5] for r in pair]
    lamps=[bool(r['pixels'][10]) for r in pair]
    ages=[r['state']['age'] for r in pair]
    if rings[0]!=rings[1] or not rings[0] or ages!=[5,4] or cells!=[15,14] or lamps!=[False,True]:
        flags.append(['Dodge boundary',rings,ages,cells,lamps])
    overlaps=[[t for t in range(62,66) if clock(i,t)['state']['blocked']] for i in (34,48)]
    if overlaps!=[[62,63,64,65]]*2:
        flags.append(['Body contact',overlaps])
    taps=[at(20),at(36),clock(50,72),at(41)]
    replies=[bool(r['pixels'][23]) for r in taps]
    if replies!=[False,True,False,False] or any(not r['pixels'][12] for r in taps):
        flags.append(['Press compared with response',replies])
    path=[center(r,23) for r in (at(36),clock(37,81),at(38))]
    if not all(path) or not path[0][1]>path[1][1]>path[2][1]:
        flags.append(['Pulse failed to travel to hub',path])
    return dict(missMm=at(25)['state']['gapMm'],detected=at(28)['state']['firstHalo'],
                firstBody=at(29)['pose']['clock'] if at(29)['state']['body'] else None,
                protectedContact=overlaps,dodgeAgeAtDetection=ages,tick60Masks=cells,
                tick60Lamps=lamps,ringCenters=rings,pulsesOnPress=replies,returnPath=path,
                chanceTicksLeft=[at(i)['pixels'][18]/80 for i in (32,40,41)])
