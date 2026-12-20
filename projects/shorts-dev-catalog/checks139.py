"""Compare Unity surface IDs and live measurements against catch139 geometry."""
from math import isclose
import catch139 as m
import score139 as score


def validate_pose(row):
    assert all(type(x)==int for x in row.values())
    assert row==score.pose(row['id'],row['tick'])
    assert bool(row['mode'])==(row['trial']==-1)
    assert not row['ray'] or row['board']
    assert not row['arrow'] or row['plan']


def lenses(row):
    if row['mode']:
        return ()
    if row['plan']:
        return (('top',445,540,10),)
    if row['view']==1:
        return (('front',540,700,5.4),)
    a=('side',480,400,8) if row['side'] else ('front',540,400,8)
    b=(('top',540,686,4) if row['id']==29 else
       ('front',540,760,8) if row['side'] else
       ('side',295,760,7) if row['view']==10 else
       ('side',680,790,5) if row['view']==11 else ('side',480,760,8))
    return a,b


def project(point,lens):
    camera,x,y,scale=lens
    u,v=m.project(point,camera)
    if camera=='top':
        u,v=v,-u
    return dict(x=float(x+u*scale),y=float(y-v*scale))


def expected(row,model):
    assert (model['radius'],model['trayRadius'],model['depthAllowance'],model['maxCenterDistance'])==(10,30,10,50)
    assert model['nearGround']==16 and model['bufferTicks']==3
    t,mode=row['clock'],row['mode']
    result=dict(decision=-1,outcome=-1,nearby=0,overlap=0,clear=0,assisted=0,contact=0,
                height=0.,trayZ=0.,distance=0.,gap=0.,screenGap=0.,depthGap=0.,jumps=[0]*8)
    for k in ('ballA','ballB','trayA','trayB'):
        result[k]=dict(x=0.,y=0.)
    if mode:
        jumps=result['jumps']
        jumps[1]=jumps[3]=-1
        for lane,rule in enumerate(('early','buffer') if mode==4 else (m.MODES[mode-1],)):
            j=m.jump(rule,t)
            jumps[lane]=round(j['height']*1000)
            jumps[lane+2]=j['launchTick'] if j['launchTick'] is not None else -1
            jumps[4]=int(j['press'])
            jumps[5]|=int(j['pending'])
            jumps[6+lane]=int(j['touch'])
        return result
    name=tuple(m.CASES)[row['trial']]
    f=m.frame(name,t)
    assert (row['x'],row['z'])==tuple(f['topBall'])
    assert row['side']==int(f['camera']=='side') and row['helped']==int(f['helpEnabled'])
    assert row['board']==int(bool(f['panel']))
    assert not row['judge'] or f['result']
    g=f['geometry']
    result.update(decision=f['decisionTick'],outcome={None:-1,'miss':0,'contact':1,'assist':2}[f['result']],
                  height=float(f['ball'][1]),trayZ=f['tray'][2])
    result.update({k:int(g[k]) for k in ('nearby','overlap','clear','assisted','contact')})
    result.update({k:g[k] for k in ('distance','gap','screenGap','depthGap')})
    for suffix,lens in zip('AB',lenses(row)):
        for key in ('tray','ball'):
            result[key+suffix]=project(f[key],lens)
    return result


def visible(row,exp):
    # Thresholds are areas actually surviving depth testing and the phone crop.
    need={9:300}
    if row['mode']:
        j=exp['jumps']
        need.update({12:8500,19:9500})
        if row['mode']==4:
            need[13]=8500
        if j[4]:
            need[14]=4100*(1+int(row['mode']==4))
        if j[5]:
            need[15]=1200
        if row['mode'] in (2,4):
            need[17]=380
        return need
    for i,(camera,x,y,k) in enumerate(lenses(row)):
        if i or not row['board']:
            need[1+i*2]=round(135*k*k)
        # A 40 cm occluder leaves only the two ends of the 60 cm tray.
        area=2100 if camera=='top' else 50 if row['board'] and not i else 110
        need[2+i*2]=round(area*k*k)
    if not row['plan']:
        need[10]=400
    if row['id']==29:
        need[6]=1200
    if row['measure']==3:
        need[7]=280
    for name,tag,count in [('arrow',5,4500),('measure',6,700),('rangeBand',7,1900),
                           ('board',8,95000),('ray',11,1600),('judge',16,9200),('accent',18,960)]:
        if row[name]:
            need[tag]=count
    return need


def matches(actual,want):
    if isinstance(want,dict):
        return isinstance(actual,dict) and set(actual)==set(want) and all(matches(actual[k],v) for k,v in want.items())
    if isinstance(want,list):
        return isinstance(actual,list) and len(actual)==len(want) and all(matches(a,b) for a,b in zip(actual,want))
    if isinstance(want,float):
        return type(actual) in (int,float) and isclose(actual,want,rel_tol=0,abs_tol=.0005)
    return type(actual)==type(want) and actual==want


def assess(row,i,trace,report_model):
    validate_pose(row)
    exp=expected(row,report_model)
    issues=[]
    for k,v in dict(frame=i,pose=row,**exp).items():
        if not matches(trace.get(k),v):
            issues.append([i,'Measurement',k,trace.get(k),v])
    if trace.get('orientation') not in (-1,1):
        issues.append([i,'Uncalibrated phone orientation'])
    pixels,safe=trace['pixels'],trace['safe']
    edges=[trace[k] for k in ('left','top','right','bottom')]
    if (any(len(a)!=20 or any(type(x)!=int for x in a) for a in [pixels,safe,*edges])
            or sum(pixels)!=1080**2 or sum(safe)!=1024*780 or min(pixels+safe)<0
            or pixels[1:]!=safe[1:]):
        issues.append([i,'Invalid masks or covered by guide'])
        return exp,issues
    need=visible(row,exp)
    bounds={}
    for tag in range(1,20):
        if safe[tag]<need.get(tag,0) or tag not in need and safe[tag]:
            issues.append([i,'Visibility',tag,safe[tag],need.get(tag,0)])
        if safe[tag]:
            x,y,a,b=bounds[tag]=[e[tag] for e in edges]
            if not (28<=x<=a<1052 and 150<=y<=b<930 and (a-x+1)*(b-y+1)>=safe[tag]):
                issues.append([i,'Outside phone',tag,bounds[tag]])
    for lane,lens in enumerate(lenses(row)):
        tag=1+lane*2
        if tag not in bounds:
            continue
        q=exp['ball'+'AB'[lane]]
        x,y,a,b=bounds[tag]
        radius=10*lens[3]
        # Some silhouettes are partially behind the real tray. No fragment
        # can cross the enclosing circle's box or bleed into the other view.
        if (max(q['x']-x,a+1-q['x'],q['y']-y,b+1-q['y'])>radius+1.1 or
                len(lenses(row))==2 and (lane==0 and b>=540 or lane==1 and y<540)):
            issues.append([i,'Ball outside camera',tag,bounds[tag]])
        if lens[0]=='side' and row['id']!=29 and abs(x-(q['x']-radius))>1.6:
            issues.append([i,'Side edge shifted',tag,x,q['x']-radius])
    if row['mode']:
        for lane,tag in enumerate((12,13)):
            if tag in bounds:
                expected_top=748-(m.COS*(exp['jumps'][lane]/1000+27)+7)*4.7
                if abs(bounds[tag][1]-expected_top)>1.6:
                    issues.append([i,'Jump height on screen',lane,bounds[tag][1],expected_top])
    return dict(id=row['id'],tick=row['tick'],bounds=bounds,**exp),issues


def comparisons(ids,trace,hashes,flags):
    def grab(i,t=60):
        return trace[ids[i,t]]
    groups={
        'miss':(3,4,5),'separation':(6,8),'direction':(9,10,11),'aim':(12,13,14),
        'radii':(15,16,17,18,20),'arrowRemoved':(21,22,23),
        'camera':(24,25,26,27,28,29),'distance':(30,32),'occlusion':(33,34,35),
        'inclusive':(36,37,38),'strict':(39,40,41),'early':(42,43,44),
        'queue':(45,46,47),'launch':(48,49,50),'replay':(51,52,53)}
    frames={}
    for name,lines in groups.items():
        samples=[ids[i,60] for i in lines]
        if len({hashes[f'{j:05}.png'] for j in samples})!=len(lines):
            flags.append(['Repeated capture',name,samples])
        frames[name]=samples
    if len({r['orientation'] for r in trace})!=1:
        flags.append(['Camera sign changed'])
    if grab(33)['pixels'][1]==0 or grab(34)['pixels'][1]!=0 or grab(34)['pixels'][3]==0:
        flags.append(['Screen should hide only the front ball'])
    if [grab(i)['outcome'] for i in (11,14,17,20,26,28,29,32,35,37,38,52,53)]!=[0,1,1,0,2,0,0,0,0,2,0,0,2]:
        flags.append(['Decision sequence changed'])
    if grab(52)['pixels'][1:5]!=grab(53)['pixels'][1:5]:
        flags.append(['Assistance moved a surface'])
    if grab(49)['jumps'][:2]!=[23333,7867] or grab(50)['jumps'][2:4]!=[28,30]:
        flags.append(['Incorrect comparison of launches'])
    return frames
