"""Read back Unity's actual 60 Hz pedestrian positions, motion and object masks."""
from math import hypot, isclose, isfinite, radians, sin

import score128 as score

SCALARS = ('view','id','tick','clock')
TRACKS = ('xs','zs','dx','dz','vx','vz','travel')


def near(a,b):
    return isclose(a,b,rel_tol=2e-6,abs_tol=2e-6)


def finite(x):
    return type(x) in (int,float) and isfinite(x)


def validate_pose(row):
    if (set(row)!=set(SCALARS+TRACKS) or any(type(row[k])!=int for k in SCALARS)
            or score.VIEWS.get(row['id'])!=row['view'] or not 0<=row['tick']<=60
            or not 0<=row['clock']<=786):
        raise ValueError('Invalid pedestrian cue')
    count = 48 if 13<=row['view']<=16 else 4 if row['view']==19 else 2
    if any(not isinstance(row[k],list) or len(row[k])!=count
           or not all(map(finite,row[k])) for k in TRACKS):
        raise ValueError('Invalid motion arrays')
    if min(row['travel'])<0 or any(not near(hypot(x,z),1.) for x,z in zip(row['dx'],row['dz'])):
        raise ValueError('Invalid path or heading')
    return count


def assess(row,i,r,model):
    count = validate_pose(row)
    p = r['pose']
    validate_pose(p)
    if (type(r['frame'])!=int or r['frame']!=i or r['orientation'] not in (-1,1)
            or any(p[k]!=row[k] for k in SCALARS)
            or any(not near(a,b) for k in TRACKS for a,b in zip(row[k],p[k]))):
        raise ValueError('Unexpected Unity state or motion')
    if (not all(finite(r[k]) for k in ('cx','cz','span','elevation','seconds'))
            or r['span']<=0 or not 0<r['elevation']<=90
            or not all(finite(r[k][a]) for k,axes in [('projected','xy'),('focus','xyz')] for a in axes)):
        raise ValueError('Invalid camera')
    pixels,safe = r['pixels'],r['safe']
    if (len(pixels)!=16 or len(safe)!=16 or sum(pixels)!=1080**2 or sum(safe)!=1024*780
            or any(type(s)!=int or type(n)!=int or not 0<=s<=n for s,n in zip(safe,pixels))):
        raise ValueError('Corrupt pedestrian object mask')
    view = row['view']
    flags = []
    def check(condition,message):
        if not condition:
            flags.append([i,view,message])
    check(near(r['seconds'],row['clock']/model['hz']),'motion clock')
    check(all(type(r[k])==int and r[k]>=0 for k in ('robots','benches','marks')),'drawing counts')
    check(type(r['highlight'])==int and -1<=r['highlight']<count,'focus index')
    x,y = r['projected']['x'],r['projected']['y']
    check(28<=x<1052 and 150<=y<930,'focus obscured by caption')
    check(sum(safe[4:])>400,'no foreground between captions')
    check(r['robots']==count and sum(safe[4:8])>100,'walkers missing from safe area')
    bench = view in (1,2,3,4,5,7,8,9,10,11,17,18)
    check(r['benches']==int(bench) and (not bench or safe[2]>0),'bench landmark')
    j=r['highlight']
    if 0<=j<count:
        z=p['zs'][j]
        if view==19:
            z+=1.57 if j<2 else -1.57
        px=540+1080*(p['xs'][j]-r['cx'])/r['span']
        py=540-1080*(z-r['cz'])*sin(radians(r['elevation']))/r['span']
        check(abs(px-x)<.01 and abs(py-y)<.01,'camera target and actor disagree')
    else:
        check(view in (13,14,15,16),'no focus actor')
    return dict(frame=i,view=view,cue=p['id'],clock=p['clock'],actors=r['robots'],
                focus=r['highlight'],projection=[x,y],geometry=safe[2],
                bodies=sum(safe[4:8]),marks=sum(safe[8:])),flags


def comparisons(ids,trace,hashes,flags):
    if len({r['orientation'] for r in trace})!=1:
        flags.append('Orientation changed')
    def sample(cue,tick):
        return trace[ids[cue,tick]]['pose']
    def gap(p,a=0,b=1):
        return hypot(*(p[k][a]-p[k][b] for k in ('xs','zs')))
    def changed(start,end,label):
        a,b = ids[start],ids[end]
        if hashes[f'{a:05}.png']==hashes[f'{b:05}.png']:
            flags.append([a,b,label])
    for a,b,label in [((10,60),(13,60),'rewind'),((16,0),(17,60),'relative'),
                      ((31,0),(32,60),'each right'),((32,60),(33,60),'pass'),
                      ((40,15),(46,30),'late group'),((51,60),(52,60),'mirror'),
                      ((54,0),(56,60),'split'),((60,60),(61,60),'exit')]:
        changed(a,b,label)
    measures = {}
    def compare(key,value,target):
        measures[key]=round(value,7)
        if not near(value,target):
            flags.append([key,value,target])
    compare('endpoint',gap(sample(10,60)),2)
    compare('rewind',gap(sample(13,60)),0)
    compare('relative',gap(sample(17,60)),0)
    compare('braking',gap(sample(25,60)),2/3)
    compare('freeBetweenRims',gap(sample(36,30))-.6,.4)
    compare('onTime',gap(sample(40,15),0,36),.5**.5)
    compare('delayed',gap(sample(46,30),0,36),.32**.5)
    compare('contacts',len(score.contacts(6)),46)
    split=sample(56,60)['zs']
    compare('blocked',split[1]-split[0],2/3)
    compare('passed',split[2]-split[3],2)
    narrow=sample(59,60)
    compare('limitedSideGap',narrow['xs'][0]-narrow['xs'][1],.4)
    compare('waitingOutside',sample(60,60)['xs'][0],.8)
    compare('exited',sample(61,60)['zs'][0],1)
    measures['exitTrial']=score.pocket_check()
    return measures
