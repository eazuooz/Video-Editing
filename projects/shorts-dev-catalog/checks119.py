"""Audit native 120 Hz trial logs. Never infer a ragdoll outcome from the point probes."""
import json
import math
from collections import Counter

import numpy as np

import impact119 as fixture
import score119 as score


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def vec(v,keys='xyz'):
    a = np.array([v[k] for k in keys],float)
    check(np.isfinite(a).all(),'Non-finite state')
    return a


def position(frame,j=0):
    return vec(frame['pieces'][j]['p'])


def quaternion(p):
    q = vec(p['q'],'xyzw')
    check(abs(np.linalg.norm(q)-1)<.0002,'Non-unit rotation')
    return q


def omega(a,b):
    v,w = a[:3],a[3]
    u,k = b[:3],b[3]
    axis = w*u-k*v-np.cross(u,v)
    dot = w*k+v@u
    if dot<0:
        axis,dot = -axis,-dot
    length = np.linalg.norm(axis)
    return np.zeros(3) if length<1e-8 else axis*(2*score.HZ*math.atan2(length,dot)/length)


def continuity(reference,previous,start,carry):
    worst = np.zeros(4)
    for a,b,c in zip(reference['pieces'],previous['pieces'],start['pieces'],strict=True):
        q = quaternion(a)
        v = (vec(a['p'])-vec(b['p']))*score.HZ if carry else np.zeros(3)
        w = omega(quaternion(b),q) if carry else np.zeros(3)
        err = [np.linalg.norm(vec(a['p'])-vec(c['p'])),abs(1-abs(q@quaternion(c))),
               np.linalg.norm(v-vec(c['v'])),np.linalg.norm(w-vec(c['w']))]
        worst = np.maximum(worst,err)
    check((worst<[.0002,.00003,.001,.003]).all(),('Handoff changed',worst))
    return worst.tolist()


def first(frames,item=None):
    return next(((t,h) for t,f in frames.items() if t>0 for h in f['hits']
                 if item is None or h['item']==item),None)


def impulse(name,frames):
    a,b = frames[0],frames[1]
    want = fixture.impulse(score.IMPULSES[name])
    dv = vec(b['pieces'][0]['v'])-vec(a['pieces'][0]['v'])
    dl = vec(b['momentum'])-vec(a['momentum'])
    check(np.allclose(dv,[want['deltaV'],0,0],atol=.001) and
          np.allclose(dl,[0,0,want['deltaL']],atol=.002),(name,'Impulse',dv,dl))
    check(all(not r['hits'] for r in frames.values()),'Unexpected obstacle')
    return dict(deltaV=dv.tolist(),deltaL=dl.tolist())


def read_trials(folder):
    meta,archive = {},{}
    for k,last in score.TRIALS.items():
        with (folder/(k+'.jsonl')).open(encoding='utf-8-sig') as f:
            head = json.loads(next(f))
            begin = -100 if k in score.PRE else 0
            check(head['name']==k and head['last']==last and head['start']==begin
                  and abs(head['step']-1/score.HZ)<1e-7,(k,'Native clock'))
            frames = {}
            for t,line in zip(range(begin,last+1),f,strict=True):
                sample = json.loads(line)
                count = 1 if k in score.HINGES or k in score.IMPULSES else 2 if k in score.BALLS else 13
                check(sample['tick']==t and len(sample['pieces'])==count and
                      sample['mode']==('pose' if t<0 or k=='run' else 'physics'),(k,t,'Sample identity'))
                for p in sample['pieces']:
                    quaternion(p)
                    for key in ('p','v','w'):
                        vec(p[key])
                for hit in sample['hits']:
                    check(0<=hit['item']<count and hit['tread'] in [x['tread'] for x in head['floors']]
                          and hit['method'] in ('solver','offset','overlap','plant'),(k,t,'Contact'))
                    if hit['method']!='solver':
                        check(not vec(hit['impulse']).any() and hit['distance']<=.00161,
                              (k,t,'Unmeasured impulse or separation'))
                frames[t] = sample
            touched = first(frames)
            check(head['first']==(touched[0] if touched else -1),(k,'Wrong first contact'))
            check(head['solverEvents']==sum(h['method']=='solver' for s in frames.values() for h in s['hits']),
                  (k,'Solver event count'))
            meta[k],archive[k] = head,frames
    return meta,archive


def summary(meta,archive):
    flags = []
    contact = {}
    for k,f in archive.items():
        methods = Counter(h['method'] for r in f.values() for h in r['hits'])
        hit = first(f)
        contact[k] = dict(first=hit,methods=dict(methods))
        if meta[k]['joined']:
            gaps = [x for t,r in f.items() if t>=0 for x in r['gaps']]
            check(len(gaps)==12*(meta[k]['last']+1),(k,'Missing joint'))
            contact[k]['maxGap'] = max(gaps)
            if max(gaps)>.055:
                flags.append([k,'Joint separation',max(gaps)])
    run = archive['run']
    for k in ('carry','zero'):
        check(all(archive[k][t]['pieces']==run[t]['pieces'] for t in range(-100,0)),
              (k,'Unequal animation'))
    for a,b in [('joined','loose'),('shoulder','rest'),('levelBalls','stepBalls')]:
        check(archive[a][0]['pieces']==archive[b][0]['pieces'],(a,b,'Unequal initial poses'))
    for k in ('stepBalls','stairs'):
        stairs = {f['tread']:f for f in meta[k]['floors']}
        for j in range(5):
            f = stairs[j]
            check(np.allclose(vec(f['p']),[(j+.5)*fixture.STEP,-fixture.RISE*j-.15,0]) and
                  np.allclose(vec(f['size']),[fixture.STEP,.30,8]) and
                  np.allclose(quaternion(f),[0,0,0,1]),(k,'Tread',j))
    check(position(run[-1],9)[1]<position(run[0],9)[1] and abs(position(run[-1],9)[1]-.068)<.0001,
          'Right toe-off phase')
    transfer = {}
    for k in ('zero','carry'):
        start = archive[k][0]
        check(meta[k]['poseError']<.0002 and meta[k]['rotationError']<.1,(k,'Pose jump'))
        transfer[k] = dict(error=continuity(run[0],run[-1],start,k=='carry'))
        check(meta[k]['first']>1,(k,'No airborne interval'))
    end = min(meta[k]['first'] for k in ('zero','carry'))-1
    for k in transfer:
        transfer[k].update(airTick=end,airX=archive[k][end]['travel'],finalX=archive[k][360]['travel'])
    if transfer['carry']['airX']<=transfer['zero']['airX']+.005:
        flags.append(['Check the pre-contact trajectories',end])
    for k in ('loose','joined'):
        distances = [np.linalg.norm(position(r,9)-position(r,0)) for r in archive[k].values()]
        contact[k]['maxHipFootDistance'] = float(max(distances))
    if contact['loose']['maxHipFootDistance']<=contact['joined']['maxHipFootDistance']:
        flags.append(['Compare separation on the incline'])
    levers,blocks,balls = {},{},{}
    for k,request in score.HINGES.items():
        check(meta[k]['target']==request and meta[k]['limited']==(k!='free'),(k,'Hinge request'))
        angles = [f['angle'] for f in archive[k].values()]
        target = fixture.shin(request,k!='free')['angle']
        levers[k] = dict(request=request,minimum=min(angles),maximum=max(angles),final=angles[-1])
        if abs(angles[-1]-target)>3 or k!='free' and (min(angles)<-3 or max(angles)>113):
            flags.append([k,'Inspect joint stops',levers[k]])
    for k,y in score.IMPULSES.items():
        check(np.allclose(vec(meta[k]['point']),[0,y,0]) and np.allclose(vec(meta[k]['kick']),[2,0,0])
              and archive[k][0]['pieces'][0]['mass']==4,(k,'Block inputs'))
        blocks[k] = impulse(k,archive[k])
    for k,surface in [('levelBalls','flat'),('stepBalls','stairs')]:
        hits = [first(archive[k],j) for j in range(2)]
        check(all(hits),(k,'Missing probe contact'))
        balls[k] = []
        for j,(t,h) in enumerate(hits):
            x = [.15,.45][j]
            reference = fixture.contact(x,.36,surface)
            check(np.allclose(position(archive[k][0],j),[x,.426,0]) and
                  abs(t-reference['seconds']*score.HZ)<=2 and reference['tread']==h['tread'],
                  (k,j,'Unexpected probe contact',t,h))
            balls[k].append(dict(tick=t,analytic=reference['seconds'],tread=h['tread'],method=h['method']))
        check((hits[0][0]==hits[1][0]) if surface=='flat' else (hits[0][0]<hits[1][0]),'Ball order')
    flat,stairs = [archive[k] for k in ('flat','stairs')]
    check(flat[0]['pieces']==stairs[0]['pieces'],'Unequal drop input')
    for k in ('flat','stairs'):
        f = archive[k]
        hit = first(f)
        check(hit is not None,(k,'No landing'))
        t = hit[0]
        r = f[t]
        speeds = [vec(r['pieces'][j]['v'])[1] for j in (9,12)]
        hits = [first(f,j) for j in (9,12)]
        travel = [np.linalg.norm(position(f[600],j)-position(f[540],j)) for j in range(13)]
        tilt = [abs((position(sample,1)-position(sample,0))[0]) for sample in f.values()]
        contact[k].update(footHits=hits,verticalAtFirst=list(map(float,speeds)),
                          finalPositions=[position(f[600],j).tolist() for j in range(13)],
                          lastHalfSecondMotion=float(max(travel)),sleeping=f[600]['sleeping'],
                          maxChestOffset=float(max(tilt)))
        if k=='stairs' and (not all(hits) or hits[0][0]>=hits[1][0] or speeds[1]>=0):
            flags.append([k,'Review cue 40 against actual first contact'])
        if max(travel)>.08:
            flags.append([k,'Still moving at last exposure',float(max(travel))])
    final = float(np.linalg.norm(position(flat[600])-position(stairs[600])))
    if final<.03:
        flags.append(['Check final pose difference'])
    f = archive['shoulder']
    check(np.allclose(vec(meta['shoulder']['kick']),[4.5,0,0]) and
          np.allclose(vec(meta['shoulder']['point']),anchor(f[0]['pieces'][3]),atol=.0001) and
          not vec(meta['rest']['kick']).any(),'Shoulder impulse location')
    onset = dict(shoulder=next((t for t,s in f.items() if np.linalg.norm(vec(s['shoulderVelocity']))>.001),None))
    for j in (1,3,4):
        onset[str(j)] = next((t for t,s in f.items() if np.linalg.norm(vec(s['pieces'][j]['v']))>.001),None)
    if not all(onset.values()) or onset['shoulder']>=onset['3']:
        flags.append(['Review lines 52 and 53. Do not assume an arm delay.',onset])
    return dict(contacts=contact,handoff=transfer,hinges=levers,blocks=blocks,probes=balls,
                shoulderFirstMotion=onset,finalPelvisDifference=final,flags=flags)


def project(trace,p):
    delta = np.asarray(p)-vec(trace['centre'])
    return [270+540*delta@vec(trace['right'])/trace['width'],
            270-540*delta@vec(trace['up'])/trace['width']]


def anchor(piece):
    q = quaternion(piece)
    u = np.array([0.,1.,0.])
    axis = u+2*np.cross(q[:3],np.cross(q[:3],u)+q[3]*u)
    return vec(piece['p'])-piece['length']*.5*axis


def coverage(rgb):
    check(rgb.shape==(1080,1080,3),'Wrong panel layout')
    # Exclude the shared ground, grid and dark background by colour.
    r,g,b = np.moveaxis(rgb.astype(np.int16),-1,0)
    item = ((r>b+18) | (g>b+8) | ((b>r+36) & (b>g+36)))
    return [int(np.count_nonzero(item[y:y+540,x:x+540])) for y in (0,540) for x in (0,540)]


def check_views(frame,row,cameras,firsts,archive):
    t = score.resolve(row,firsts)
    check(len(cameras)==4,'Two matched pairs required')
    for j,c in enumerate(cameras):
        k = row['left' if j%2==0 else 'right']
        time = 0 if row['view'] in (5,10) and j%2==0 else t
        check((c['frame'],c['id'],c['tick'],c['view'],c['panel'],c['column'],c['time'],c['trial'])==
              (frame,row['id'],row['tick'],row['view'],j//2,j%2,time,k),(frame,j,'Wrong exposure'))
        check(c['width']>0 and all(c[v]==cameras[j//2*2][v] for v in ('centre','right','up','width')),
              (frame,j,'Comparison lens changed'))
        state = archive[k][time]
        right,up = vec(c['right']),vec(c['up'])
        dots = [sum(right*right),sum(up*up),sum(right*up)]
        check(np.allclose(dots,[1,1,0],atol=.0001) and right[0]>0 and up[1]>0,
              (frame,j,'Bad camera axes'))
        xy = [a for p in state['pieces'] for a in project(c,vec(p['p']))]
        check(np.allclose(c['centres'],xy,rtol=0,atol=.08),(frame,j,'Body projection'))
        hits = [a for hit in state['hits'] for a in project(c,vec(hit['point']))]
        check(np.allclose(c['contacts'],hits,rtol=0,atol=.08),(frame,j,'Contact mark'))
        body = len(state['pieces'])==13
        peel = row['view']==3 and (row['id']>12 or row['id']==12 and row['tick']>=30)
        skin = j<2 and body and k!='loose' and not (j==1 and (peel or row['view']==13))
        check(c['skin']==skin and c['background']==(j<2 and k in ('stairs','stepBalls')),
              (frame,j,'Wrong skin or stair'))
        for key,part in ([('knee',8),('shoulder',3)] if body else [('ankle',0)]):
            check(np.allclose(c[key],project(c,anchor(state['pieces'][part])),atol=.08),
                  (frame,j,key))
        check(np.allclose(c['launch'],project(c,position(archive[k][0])),atol=.08),
              (frame,j,'Wrong origin'))
        if not c['panel']:
            check(min(xy)>6 and max(xy)<534,(frame,j,'Body outside upper panel'))
    return t
