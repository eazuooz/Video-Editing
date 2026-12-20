"""Validate the C# replay against Python and independently read the visible masks."""
from math import isclose, isfinite
from functools import lru_cache
import remote130 as model
import score130 as score


@lru_cache(None)
def _report():
    return model.report()


def project(view,x):
    """Thirds of a millimetre to a horizontal pixel boundary."""
    cx,span = score.camera(view)
    return 540+(x/3000-cx)*1080/span


def edges(v,r,tag):
    if tag==4 and (r['lower']<0 or r['hidden']):
        return None
    x = r['ux'] if tag==3 else r['lx']
    return project(v,x-900),project(v,min(x+900,1500) if r['cover'] else x+900)


def validate_pose(row):
    if (not isinstance(row,dict) or any(type(x)!=int for x in row.values())
            or row!=score.pose(row.get('id'),row.get('tick'))):
        raise ValueError('Noncanonical tap pose')
    r = score.expected(row)
    v = row['view']
    assert r['shown']<=r['wanted']<=row['clock'] and r['latest']<=row['clock']-3
    for tag in (3,4):
        span = edges(v,r,tag)
        if span:
            assert 28<=span[0]<span[1]<=1052 and span[1]-span[0]>=32
    assert not (r['topPass'] and not r['topHit'])
    assert not (r['bottomPass'] and not r['bottomHit'])
    assert not (r['bottomFail'] and r['bottomHit'])
    assert not (r['expired'] and r['award'])
    if v==18 and r['topTap']:
        assert project(v,r['tap']-30)-edges(v,r,3)[0]>12
        assert edges(v,r,4)[0]-project(v,r['tap']+30)>50
    return r


def mask_minima(row,r):
    v,k = row['view'],row['clock']
    m = [1,100000,60,7000,0,0,0,0,0,0,0,300,0,0,0,0]
    if edges(v,r,4):
        m[4] = 2200 if r['cover'] else 7000
    if r['cover']:
        m[5] = 50000
    for tag,name in enumerate(('topTap','bottomTap','topPass','bottomFail','bottomPass'),6):
        if r[name]:
            m[tag] = (65 if v==18 else 240) if tag<8 else 3000
    if v in (2,7) or (v==11 and k>=31):
        m[12] = 440
    if v==5 or r['active']>=0:
        m[13] = 620
    if v in (5,8,13):
        m[14] = 900
    if v in (3,4,9,10,12,14,15,16):
        m[15] = 3400
    return m


def assess(row,i,trace,report):
    expected = validate_pose(row)
    v = row['view']
    if report!=_report():
        raise ValueError('Unexpected model report')
    if (trace['frame']!=i or trace['pose']!=row or trace['orientation'] not in (-1,1)
            or trace['pillars']!=2 or trace['state']!=expected
            or any(type(x)!=int for x in trace['state'].values())):
        raise ValueError(('Replay mismatch',i,trace['state'],expected))
    cx,span = score.camera(v)
    for name,value in zip(('cx','cz','span','elevation','seconds'),
                          (cx,0,span,62,row['clock']/60),strict=True):
        if not isfinite(trace[name]) or not isclose(trace[name],value,abs_tol=1e-5):
            raise ValueError(('Incorrect camera or clock',i,name,trace[name],value))
    for key in ('pixels','safe','left','right','top','bottom'):
        if len(trace[key])!=16 or any(type(x)!=int for x in trace[key]):
            raise ValueError(('Malformed masks',i,key))
    all_px,safe = trace['pixels'],trace['safe']
    if sum(all_px)!=1080**2 or sum(safe)!=1024*780:
        raise ValueError(('Incomplete readback',i))
    issues = []
    boxes = {}
    for tag,minimum in enumerate(mask_minima(row,expected)):
        a,b,c,d = [trace[key][tag] for key in ('left','top','right','bottom')]
        area = all_px[tag]
        if not 0<=safe[tag]<=area:
            raise ValueError(('Impossible visible count',i,tag))
        if not area:
            if (a,b,c,d)!=(1080,1080,-1,-1):
                raise ValueError(('Bad empty box',i,tag))
        elif not (0<=a<=c<1080 and 0<=b<=d<1080 and (c-a+1)*(d-b+1)>=area):
            raise ValueError(('Bad visible box',i,tag))
        if safe[tag]<minimum or (not minimum and area):
            issues.append([i,'Missing or unexpected surface',tag,safe[tag],area,minimum])
        if not area or tag==0:
            continue
        boxes[str(tag)] = [a,b,c,d]
        if area!=safe[tag]:
            issues.append([i,'Object clipped by a caption or edge',tag,area-safe[tag]])
        if tag in (3,4):
            predicted = edges(v,expected,tag)
            if predicted and max(abs(a-predicted[0]),abs(c+1-predicted[1]))>1.2:
                issues.append([i,'Lamp x bounds',tag,a,c,predicted])
        if tag in (6,7) and abs((a+c+1)/2-project(v,expected['tap']))>1:
            issues.append([i,'Tap x',tag,a,c])
        if tag==5 and abs(a-project(v,1500))>1.2:
            issues.append([i,'Cover boundary',a])
        if tag in (3,6,8) and not 195<=b<=d<=455:
            issues.append([i,'Upper lane',tag,b,d])
        if tag in (4,7,9,10) and not 620<=b<=d<=890:
            issues.append([i,'Lower lane',tag,b,d])
        if tag==13:
            pointer = (project(v,expected['ux']) if v==5 else
                       540+1080*.054*(expected['active']-expected['first']-6))
            if abs((a+c+1)/2-pointer)>1:
                issues.append([i,'History or interpolation pointer',a,c,pointer])
    return dict(frame=i,pose=row,state=expected,safe=safe,visibleBounds=boxes),issues


def comparisons(ids,trace,hashes,flags):
    if len({t['orientation'] for t in trace})!=1:
        raise ValueError('Changing orientation')
    if len(ids)!=len(trace) or len(hashes)!=len(trace):
        raise ValueError('Incomplete pilot series')
    by_view = {}
    for (i,t),n in ids.items():
        row = trace[n]['pose']
        if (row['id'],row['tick'])!=(i,t):
            raise ValueError('Incorrect shot index')
        by_view.setdefault(row['view'],{}).setdefault(row['clock'],n)
    # These pairs must differ in the raw PNG, before captions are attached.
    pairs = [((9,0),(11,60)),((12,0),(14,60)),((15,0),(17,60)),
             ((21,0),(23,60)),((27,0),(29,60)),((30,0),(32,60)),
             ((36,60),(37,60)),((37,60),(40,60)),((41,0),(43,60)),
             ((49,60),(52,60)),((53,0),(53,60)),((56,0),(58,60))]
    for a,b in pairs:
        if hashes[f'{ids[a]:05}.png']==hashes[f'{ids[b]:05}.png']:
            flags.append([ids[a],ids[b],'Expected a visible change'])
    runs = {}
    for v in (3,4):
        seq = [trace[by_view[v][k]] for k in range(30,43)]
        records = []
        for tag in (3,4):
            x = [(q['right'][tag]+q['left'][tag]+1)/2 for q in seq]
            steps = [round((b-a)*4.1/1080,4) for a,b in zip(x,x[1:])]
            ref = _report()['movement']['latest' if tag==3 else 'buffered']
            if (steps.count(0)!=ref['stationary'] or
                    any(abs(a-b)>.004 for a,b in zip(steps,ref['increments'],strict=True))):
                flags.append([v,tag,'Different measured movement',steps])
            records.append(dict(centresPx=x,stepsM=steps))
        runs['D'+str(v)] = records
    def at(i):
        return trace[ids[i,60]]
    if at(36)['pixels'][4]==0 or at(37)['pixels'][4] or at(40)['pixels'][4]:
        flags.append(['Check last visible edge at 32 and full cover at 33 and 34'])
    if any((at(i)['left'][4],at(i)['right'][4])!=(at(27)['left'][4],at(27)['right'][4])
           for i in range(28,33)):
        flags.append(['Live position moved during history lookup'])
    if not at(49)['pixels'][4] or at(52)['pixels'][4]:
        flags.append(['Record must disappear after the inclusive limit'])
    t = at(58)
    if not (t['left'][3]<t['left'][6]<=t['right'][6]<t['left'][4]
            and t['left'][7]==t['left'][6] and t['right'][7]==t['right'][6]):
        flags.append(['Turn edge or unequal tap location'])
    # Comparison uses the full dot extents on both tracks.
    return dict(movement=runs,visibleChanges=pairs,
                lowerLampPixels=[at(i)['pixels'][4] for i in (35,36,37,40)],
                turnEdgePx=[t['left'][3],t['left'][6],t['right'][6],t['left'][4]])
