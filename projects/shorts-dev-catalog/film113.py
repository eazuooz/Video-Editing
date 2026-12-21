"""Render only the remaining wave basin poses using the existing V2 cameras and GPU guard."""
from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess
import sys
import time

import assembly106 as slot
import clock113 as clock
import pilot113 as tank
import pilot113_v2 as pilot
import run_remaining as queue
import ripple113 as score
from series import D, O, P, Q, R, W, disk, guard, read, reserve, sha

ROOT=Q/'113'
WAIT=W/'film113-wait.json'
ACTIVE=W/'film113-worker.json'
PROGRAMS=('clock113.py','film113.py','test_clock113.py','test_film113.py','pilot113.py','pilot113_v2.py',
          'pond113.py','ripple113.py','lock113.py','tide113.py','cue100.py','flight106.py',
          'catalog_raw.py','assembly106.py','assembly103.py','run_remaining.py','series.py','narrate.py')
INPUT=P/'trials/113-camera-source-v1.json'
require=clock.require


def separate(rows,earlier):
    saved={(r['id'],r['tick']):(i,r) for i,r in enumerate(earlier)}
    require(len(saved)==len(earlier),'Pilot repeats')
    layout=[]
    missing=[]
    seen=set()
    for r in rows:
        key=(r['id'],r['tick'])
        require(key not in seen and r==score.pose(*key),'Unexpected state')
        seen.add(key)
        if key in saved:
            i,prior=saved.pop(key)
            require(r==prior,'Pilot mismatch')
            layout.append(['pilot',i])
        else:
            layout.append(['film',len(missing)])
            missing.append(r)
    require(not saved,'Pilot frame lost')
    return missing,layout


def prepare():
    require(113 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(113)
            and not (O/'113').exists() and not (P/'delivery/113.json').exists(),'Check 113 scope')
    job,rows,_=clock.build(*clock.recordings())
    timeline=clock.path(job)
    require(read(timeline)==job and job['frames']==5906 and len(rows)==641,'Timing changed')
    key,cfg,settings,pilot_data=pilot.prepare()
    previous=W/(pilot.PREFIX+key)
    proof=clock.source.pinned(clock.source.PROOF,'1cadbb8325e43a7e3263aa34bb91e7a30ea221d75db70081e7e8afb9837e0ca3')
    require(cfg==proof['inputs'] and Path(proof['capture'])==previous and not proof['flags'] and
            sha(previous/'trace.jsonl')==proof['trace'] and sha(previous/'axis.csv')==proof['axisHash']
            and sha(previous/'geometry.csv')==proof['geometry'] and len(proof['frames'])==179
            and sha(previous.with_suffix('.jsonl'))==sha256(pilot_data).hexdigest()==cfg['score']
            and sha(previous.with_suffix('.txt'))==sha256(settings).hexdigest()==cfg['settings']
            and all(sha(previous/name)==h for name,h in proof['frames'].items()),'Pilot changed')
    require(all(sha(R/k)==h for k,h in cfg['assets'].items()) and
            all(sha(tank.editor/name)==h for name,h in cfg['unity'].items()),'Asset or Unity source change')
    missing,layout=separate(rows,list(pilot.ref.pilot()))
    require(len(missing)==462 and sum(len(r['panels'])for r in missing)==646,'Check number of poses')
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in missing).encode()
    meta=dict(n=113,plan=clock.PLAN,gate=clock.GATE,voice=clock.VOICE,timing=sha(timeline),
              timingPath=timeline.name,programs={k:sha(P/k) for k in PROGRAMS},pilot=key,inputs=cfg,
              count=len(missing),reused=len(proof['frames']),all=len(rows),layout=layout,
              score=sha256(data).hexdigest(),entry=cfg['entry'],localReviewOnly=True,
              humanApproved=False,sourceAudio=False)
    filmkey=clock.source.digest(meta)[:16]
    require(filmkey!=key,'Pilot collision')
    return filmkey,meta,settings,data


def checked(key):
    require(__debug__ and sha(INPUT)==key,'Expected reviewed camera spec')
    result=prepare()
    k,meta,_,_=result
    src=read(INPUT)
    require(src['key']==k and src['parameters']==meta and src['testsPassed']>0,'Check camera preflight')
    require(all(sha(P/f)==h for f,h in read(P/'trials/remaining98-programs.json').items()),'Runner changed')
    return result


def acquire(folder,attempt,settings,data,meta,g,ticket):
    require(not list(W.glob(folder.name+'*')) and not attempt.exists(),'Check prior attempt')
    cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
    require(Path(cache).resolve().is_relative_to(D.resolve()),'Unity cache')
    require(not (R/tank.unity/'Temp/UnityLockfile').exists(),'Editor busy')
    require(all(sha(tank.editor/name)==h for name,h in meta['inputs']['unity'].items()),'Unity source')
    tank.write_once(folder.with_suffix('.txt'),settings)
    tank.write_once(folder.with_suffix('.jsonl'),data)
    tank.once(attempt,meta)
    log=folder.with_suffix('.log')
    cmd=[meta['inputs']['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/tank.unity),
         '-executeMethod',meta['entry'],'-giCustomCacheLocation',cache,'-logFile',str(log)]
    print('Unity basin',folder.name,meta['count'],'additional poses',flush=True)
    proc=subprocess.Popen(cmd,env=dict(os.environ,BASIN113_V2_KEY=folder.name.split('-')[-1]),cwd=R,
                          stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        ticket.update(child=g.identity(proc.pid))
    finally:
        rc=proc.wait()
    if rc:
        raise RuntimeError((rc,log))
    require((folder/'done.txt').read_text('utf-8-sig').strip()==f"{meta['inputs']['engine']['version']} {meta['count']}",
            'Check Unity completion')
    require(len(list(folder.glob('*.png')))==meta['count'],'Missing Unity output')
    rows=[json.loads(s) for s in data.splitlines()]
    trace=[json.loads(line)for line in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines()]
    axis=pilot.orientation((folder/'axis.csv').read_text('utf-8-sig'))
    mesh=pilot.calibration((folder/'geometry.csv').read_text('utf-8-sig'))
    require(len(trace)==646,'Missing trace row')
    flags=[]
    offset=0
    for i,r in enumerate(rows):
        for j in range(len(r['panels'])):
            try:
                pilot.match(r,i,j,trace[offset],mesh)
            except ValueError as error:
                flags.append([i,j,str(error)])
            offset+=1
    hashes={name:sha(folder/name)for name in ('done.txt','axis.csv','trace.jsonl','geometry.csv')}
    proof=dict(inputs=sha(attempt),logs=hashes,traceCount=len(trace),axis=axis,flags=flags,
               frames={p.name:sha(p) for p in sorted(folder.glob('*.png'))},visualReview=False,
               humanApproved=False,accepted=False)
    tank.once(ROOT/(folder.name+'-native.json'),proof)
    print('Complete',len(trace),'trace entries, coverage flags',len(flags),flush=True)


def idle(g):
    return (slot.base.permitted(g) and not any(p!=ACTIVE for p in W.glob('*worker.json'))
            and not g.LEASE.exists() and not read(queue.session)['child'] and not read(queue.state)['job']
            and not (R/tank.unity/'Temp/UnityLockfile').exists()
            and not any(p!=queue.session for p in W.glob('*-session.json'))
            and not g.busy_reason())


def once(key):
    k,meta,settings,data=checked(key)
    folder=W/(pilot.PREFIX+k)
    attempt=ROOT/(folder.name+'-attempt.json')
    require(not attempt.exists() and not list(W.glob(folder.name+'*')),'Inspect existing work')
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while slot.base.permitted(g):
            if (W/'finish114-wait.json').exists() or list(queue.ready(113)) or not slot.clear(g):
                time.sleep(12)
                continue
            ticket=g.SingleWorker(path=ACTIVE)
            ticket.acquire()
            try:
                if not idle(g):
                    time.sleep(2)
                    continue
                require(checked(key)==(k,meta,settings,data),'Changed film proposal')
                if not idle(g):
                    continue
                disk()
                with reserve('basin113-camera'):
                    acquire(folder,attempt,settings,data,meta,g,ticket)
                return
            finally:
                ticket.close()
    finally:
        wait.close()


if __name__=='__main__':
    if sys.argv[1:]==[]:
        k,meta,_,_=prepare()
        print(k,meta['count'],meta['reused'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Use --once with signed 113 camera source SHA')
