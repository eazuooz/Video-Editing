"""Cross-check the harbour pilot against independent search and scheduling results."""
from math import isfinite


def bars(view,clock,model):
    counts=[]
    for panel,key in [(17,'simultaneous'),(18,'staggered')]:
        for step,item in enumerate(model[key]):
            counts.append(item['decisions'] if view==19 or (view==panel and step<=clock) else 0)
    return counts


def assess(row,i,r,model):
    if r['frame']!=i or row!=r['pose'] or r['orientation'] not in (-1,1):
        raise ValueError('Out of order or uncalibrated camera')
    if (not all(isfinite(r[k]) for k in ('seconds','cx','cz','span','elevation'))
            or not 0<r['span'] or not 0<r['elevation']<=90):
        raise ValueError('Camera transform')
    pixels,safe=r['pixels'],r['safe']
    if (len(pixels)!=16 or len(safe)!=16 or sum(pixels)!=1080*1080 or sum(safe)!=1024*780
            or any(type(n)!=int or type(m)!=int or not 0<=m<=n for n,m in zip(pixels,safe))):
        raise ValueError('Corrupt object mask')
    view,clock=row['view'],row['clock']
    flags=[]
    def check(condition,message):
        if not condition:
            flags.append([i,view,message])
    check(abs(r['seconds']-clock/60)<1e-6,'simulation frame')
    check(r['ships']==r['boats'] and r['lights']==r['lit'] and 0<=r['lit']<=r['boats'],'geometry count')
    check(not any(pixels[14:]),'unrecognised masks')
    check(sum(safe[3:])>400,'no foreground in guide-safe area')
    check(r['candidates']==model['candidates'] and r['hits']==len(model['hits']),'search origin')
    check(r['allTests']==model['allTests'] and r['localTests']==model['localTests'],'query counts')
    check(r['accepted']==model['accepted'] and r['equalLists']==model['count'],'individual neighbour lists')
    check(r['packedTests']==model['oneCell'],'one-cell degeneracy')
    if view in (1,2,17,18,22):
        check(r['boats']==model['count'] and sum(safe[4:6])>1000,'fleet visibility')
    if view==2:
        check(r['dock'] and safe[2]>0 and safe[3]>0,'dock and original cargo box')
    if view in (1,16,17,18,22):
        if view==16:
            expected=int(clock==0)
            check(r['boats']==1,'single boat')
        else:
            mode='simultaneous' if view==17 else 'staggered'
            expected=model[mode][clock%model['period']]['decisions']
        check(r['lit']==expected,'decision lamps')
        check(bool(safe[6])==bool(expected),'visible decision lamps')
    if view in (17,18,19):
        check(r['bars']==bars(view,clock,model),'bar counts or common frame order')
    if view in (20,21):
        policy=model['emergency']
        check(r['yellowStop']==int(clock>=policy['nextQuery']),'scheduled emergency response')
        check(r['tealStop']==int(clock>=policy['event']),'immediate emergency response')
    probe=dict(row=row,frame=i,viewWidth=r['span'],lamps=r['lit'],boats=r['boats'],
               visibleLampPixels=safe[6],visibleCargoPixels=safe[3],safeShapes=sum(safe[8:]))
    return probe,flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        raise ValueError('Camera orientation changed')
    results=[]
    for first,last,meaning in [(3,4,'moving fleet'),(16,17,'opposite directions'),
                               (25,29,'diagonal cell'),(33,35,'candidate filter'),
                               (42,44,'crowded dock'),(48,50,'heading and motion'),
                               (51,52,'simultaneous lamps'),(54,56,'six groups'),
                               (64,65,'emergency'),(66,67,'sailing away')]:
        a,b=ids[first,0],ids[last,60]
        if hashes[f'{a:05}.png']==hashes[f'{b:05}.png']:
            flags.append([a,b,meaning+' unchanged'])
        results.append(dict(start=a,end=b,check=meaning))
    return results
