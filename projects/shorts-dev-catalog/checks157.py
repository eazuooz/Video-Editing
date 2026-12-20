"""Check the actual field at the bridge and the four projected centres."""
from base64 import b64decode
from math import isclose
import score157 as score

expected=score.expected


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['lastSeparated']==28
    state=expected(row)
    actual=trace['state']
    assert all(actual[k]==state[k] for k in ('pair','gate','glow','joined','x'))
    assert len(actual['y'])==len(state['y']) and all(abs(a-b)<.001 for a,b in zip(actual['y'],state['y']))
    assert isclose(actual['mid'],state['mid'],abs_tol=1e-5)
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert [trace[k] for k in ('cx','cz','span','elevation')]==[0,0,1080,24]
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=1e-5)
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=a<=b for a,b in zip(inside,pix))
    ids=b64decode(trace['probe'],validate=True)
    sampled=21 if state['glow'] else 22
    mid=sampled if state['glow'] or state['joined'] else 20
    flags=[]
    if ids!=bytes([mid]+[sampled]*4):
        flags.append([i,'Field at midpoint or ball centre',list(ids),mid,sampled])
    def coverage(tag,minimum):
        if pix[tag]!=inside[tag] or inside[tag]<minimum or (minimum==0 and pix[tag]!=0):
            flags.append([i,'Coverage',tag,inside[tag],pix[tag],minimum])
        if minimum and not (28<=trace['left'][tag]<=trace['right'][tag]<1052 and
                150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Mask outside safe bounds',tag])
    for tag in (2,3,10,11):
        coverage(tag,3000)
    for tag in (8,9):
        coverage(tag,3500 if state['gate'] else 0)
    for tag in (12,13):
        coverage(tag,240 if state['pair'] else 0)
    for tag in (21,22):
        coverage(tag,8400 if tag==sampled else 0)
    zoom=1.78 if state['pair'] else 1.
    for j in range(4):
        tag=4+j
        if j>=len(state['x']):
            coverage(tag,0)
            continue
        coverage(tag,3700*zoom**2)
        x=(trace['left'][tag]+trace['right'][tag]+1)*.5
        y=(trace['top'][tag]+trace['bottom'][tag]+1)*.5
        if abs(x-284-state['x'][j]*zoom)>2 or abs(y-540+state['y'][j]*zoom*.913545)>4:
            flags.append([i,'Projected ball centre',j,x,y])
    return dict(frame=i,id=row['id'],tick=row['tick'],view=row['view'],
                probes=list(ids),mid=state['mid'],visible=inside[2:23]),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def index(view,frame):
        return next(i for i,r in enumerate(trace) if
                    (r['pose']['view'],r['pose']['clock'])==(view,frame))
    for view,t,want in [(13,28,20),(13,29,22),(15,91,22),(15,92,20)]:
        r=trace[index(view,t)]
        if b64decode(r['probe'])[0]!=want:
            flags.append(['Incorrect crossing',view,t,want])
    first,last=[trace[index(4,t)] for t in (23,37)]
    for tag in (4,5,6,7):
        delta=last['top'][tag]-first['top'][tag]
        if abs(delta-(210 if tag in (5,6) else 0))>3:
            flags.append(['Chute',tag,delta])
    if len({hashes[f'{ids[k]:05}.png'] for k in ids if k[0] in (51,52,53)})!=1:
        flags.append('Motion during freeze')
    return dict(firstJoined=29,firstSplit=92,release=24,firstBounce=42,freeze=36)
