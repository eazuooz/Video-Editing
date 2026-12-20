"""Flight readback, projected visibility, matched clocks and search controls."""
from math import cos,hypot,isclose,isfinite,radians,sin

import score129 as score

SCALARS=('view','id','tick','clock','wing','focus')
TRACKS=('xs','zs','vx','vz','historyX','historyZ','phase')


def near(a,b):
    return isclose(a,b,abs_tol=2e-6,rel_tol=2e-6)


def validate_pose(row):
    if set(row)!=set(SCALARS+TRACKS) or any(type(row[k])!=int for k in SCALARS):
        raise ValueError('Missing or invalid flight cue')
    expected=score.pose(row['id'],row['tick'])
    if any(row[k]!=expected[k] for k in SCALARS):
        raise ValueError('Wrong clock or focus')
    for k in TRACKS:
        a,b=row[k],expected[k]
        if (type(a)!=list or len(a)!=len(b) or any(
            type(x) not in (float,int) or not isfinite(x) or not near(x,y) for x,y in zip(a,b))):
            raise ValueError('Wrong track or neighbour set '+k)
    if any(type(n)!=int for n in row['phase']):
        raise ValueError('Invalid grid mask')
    return len(row['xs'])


def assess(row,i,r,model):
    n=validate_pose(row)
    p=r['pose']
    validate_pose(p)
    if (r['frame']!=i or r['orientation'] not in (-1,1)
            or any(row[k]!=p[k] for k in SCALARS) or model['hz']!=60):
        raise ValueError('Unexpected episode, frame or axis')
    pixels,safe=r['pixels'],r['safe']
    if (len(pixels)!=16 or len(safe)!=16 or sum(pixels)!=1080**2 or sum(safe)!=1024*780
            or any(type(s)!=int or type(t)!=int or not 0<=s<=t for s,t in zip(safe,pixels))):
        raise ValueError('Invalid surface counts')
    flags=[]
    def check(ok,why):
        if not ok:
            flags.append([i,row['view'],why])
    check(n==r['birds'] and r['rocks']==3 and r['marks']>0,'scene population')
    check(near(r['seconds'],row['clock']/60),'flight clock')
    check(r['highlight']==p['focus'],'wrong focal bird')
    check(safe[1]>15 and safe[2]>15 and sum(safe[3:5])>100,'bodies or wings')
    check(safe[14]>50,'bank out of view')
    check(sum(safe[8:14])>100,'no annotations')
    check(safe[6]>10 and safe[7]>3,'heads or beaks')
    j=p['focus']
    a=r['focus']
    check(near(a['x'],p['xs'][j]) and near(a['z'],p['zs'][j]),'focus not at measured position')
    scale=1080/r['span']
    el=radians(r['elevation'])
    locations=[]
    for x,z in zip(p['xs'],p['zs']):
        u=540+(x-r['cx'])*scale
        v=540-((z-r['cz'])*sin(el)+a['y']*cos(el))*scale
        locations.append([round(u,2),round(v,2)])
        check(28<=u<1052 and 150<=v<930,'centre under captions')
    xy=r['projected']
    check(hypot(xy['x']-locations[j][0],xy['y']-locations[j][1])<.02,'projected focus')
    return dict(id=p['id'],tick=p['tick'],clock=p['clock'],focus=j,centres=locations,
                birds=n,visible=safe[1:8],marks=r['marks']),flags


def comparisons(ids,trace,hashes,flags):
    checks=[]
    for ctrl,expt in ((15,18),(20,23),(25,27),(30,32),(39,45)):
        a,b=(ids[(i,60)] for i in (ctrl,expt))
        x,y=trace[a],trace[b]
        if (any(x[k]!=y[k] for k in ('span','elevation','cx','cz','seconds'))
                or hashes[f'{a:05}.png']==hashes[f'{b:05}.png']
                or x['pose']['xs']==y['pose']['xs']):
            flags.append([a,b,'mismatched controls or identical outcome'])
        checks.append([a,b])
    for cue in score.VIEWS:
        if len({hashes[f'{ids[cue,t]:05}.png'] for t in (0,30,60)})!=3:
            flags.append([cue,'static flight'])
    return checks
