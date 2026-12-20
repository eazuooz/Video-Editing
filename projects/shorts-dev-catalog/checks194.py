"""Test both rows against direct reconstruction at the same instant."""
from base64 import b64decode
from math import isclose
import score194 as score

expected=score.expected


def measure(a,view):
    return {20:sum(a['gaps']),21:a['lead'],24:a['tail']}


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and not report_model['benchmark']
    assert trace['orientation'] in (-1,1) and trace['parcels']==2
    assert trace['cx']==trace['cz']==0 and trace['elevation']==60
    assert isclose(trace['span'],4.35,abs_tol=.00001)
    assert isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    assert trace['state']==a
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    flags=[]
    probes=b64decode(trace['probe'],validate=True)
    if list(probes)!=list(range(7,19)):flags.append([i,'Loaf centers',list(probes)])
    for tag in range(3,26):
        if not pix[tag]:continue
        if inside[tag]!=pix[tag] or not (28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for tag in range(3,20):
        if inside[tag]<(270 if tag==19 else 660):
            flags.append([i,'Missing object',tag])
    for tag in (22,23):
        if bool(pix[tag])!=(row['caseName']=='closed'):flags.append([i,'Gate',tag])
    if bool(pix[25])!=(row['view']==4 and row['clock']==1):flags.append([i,'First step'])
    for j in range(12):
        tag=7+j
        x=539.5+(a['front'][j%6]-190)*1080/435
        if abs(x-(trace['left'][tag]+trace['right'][tag])/2)>2:
            flags.append([i,'Belt position',tag,x])
        if (trace['bottom'][tag]<540)!=(j<6):flags.append([i,'Belt order',tag])
    for tag,cm in measure(a,row['view']).items():
        if not cm:
            if pix[tag]:flags.append([i,'Closed gap',tag])
            continue
        h=trace['bottom'][tag]-trace['top'][tag]+1
        if not 15<=h<=18 or abs(pix[tag]-h*cm*1080/435)>h*6:
            flags.append([i,'Gap length',tag,cm,pix[tag],h])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:flags.append('Orientation changed')
    def at(key):
        return trace[ids[key,60]]['state']
    if at(45)['lead'] or at(46)['gaps'][0]!=4 or any(at(53)['gaps']):
        flags.append('Wrong jam sequence')
    for pair in ((11,12),(27,29),(46,47),(48,50),(51,52)):
        if len({hashes[f'{ids[k,60]:05}.png'] for k in pair})!=2:flags.append(['No contrast',pair])
    return dict(exitTick=15,stopTick=75,loaves=6,visibleCenters=12)
