"""A visible courier, its real contact positions, the landing ledge and delivery point."""
from base64 import b64decode
from math import isclose, radians, cos, sin
import score174 as score

expected=score.expected


def assess(row,i,trace,report_model):
    assert trace['pose']==row and trace['frame']==i and report_model['ledge']==3.7
    assert trace['orientation'] in (-1,1) and trace['parcels']==1
    assert trace['cx']==2 and trace['cz']==0 and isclose(trace['span'],8.4,abs_tol=.00001)
    assert trace['elevation']==8 and isclose(trace['seconds'],row['clock']/60,abs_tol=.00001)
    a=expected(row)
    for key,value in a.items():
        assert isclose(trace['state'][key],value,abs_tol=.00001) if type(value)==float else trace['state'][key]==value
    pix,inside=trace['pixels'],trace['safe']
    assert len(pix)==len(inside)==32 and sum(pix)==1080**2 and sum(inside)==1024*780
    assert all(0<=x<=y for x,y in zip(inside,pix))
    probes=b64decode(trace['probe'],validate=True)
    flags=[]
    if probes!=bytes((7,5)):
        flags.append([i,'Missing visor or box',list(probes)])
    for tag in range(2,32):
        if not pix[tag]:
            continue
        if inside[tag]!=pix[tag] or not(28<=trace['left'][tag]<=trace['right'][tag]<1052
                and 150<=trace['top'][tag]<=trace['bottom'][tag]<930):
            flags.append([i,'Safe area',tag])
    for tag,minimum in [(4,60),(5,1600),(6,1350),(7,650)]:
        if inside[tag]<minimum:
            flags.append([i,'Lost part',tag,inside[tag]])
    for k,visible in [(8,a['flash']),(9,a['dust'] or a['launch']),(10,a['launch'])]:
        if bool(inside[k])!=visible:
            flags.append([i,'Contact cue',k])
    x=(trace['left'][7]+trace['right'][7])*.5
    y=(trace['top'][7]+trace['bottom'][7])*.5
    ex=539.5+(a['x']-2)*1080/8.4
    ey=539.5-((a['y']+.36-2.16)*cos(radians(8))-.24*sin(radians(8)))*1080/8.4
    if abs(ex-x)>3 or abs(ey-y)>3:
        flags.append([i,'Trajectory mismatch',x,y,ex,ey])
    return dict(id=row['id'],frame=i,tick=row['tick'],state=a,x=x,y=y),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def end(n):
        return trace[ids[n,60]]
    if end(34)['top'][7] >= end(33)['top'][7]-85:
        flags.append('Lost sliding contrast')
    if abs(end(33)['top'][7]-end(35)['top'][7])>3:
        flags.append('Inconsistent ground height')
    for n in (5,14,23,47,53,56):
        if not end(n)['state']['goal']:
            flags.append(['Missed landing',n])
    for first,second in ((14,17),(17,23),(33,34),(44,47)):
        if hashes[f'{ids[first,60]:05}.png']==hashes[f'{ids[second,60]:05}.png']:
            flags.append(['Lost contrast',first,second])
    return dict(jump=1.5,opening=3.70,withoutSlide=60,withSlide=108)
