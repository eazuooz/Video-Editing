"""Render only the remaining shell tank poses using the existing shell project and GPU guard."""
from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess
import sys
import time

import assembly106 as slot
import clock114 as clock
import pilot114 as tank
import pilot114_v3 as pilot
import run_remaining as queue
import score114 as score
from series import D, O, P, Q, R, W, disk, guard, read, reserve, sha

ROOT=Q/'114'
WAIT=W/'film114-wait.json'
ACTIVE=W/'film114-worker.json'
PROGRAMS=('clock114.py','film114.py','test_clock114.py','pilot114.py','pilot114_v2.py','pilot114_v3.py',
          'checks114.py','tankview114.py','guide114.py','score114.py','lock114.py','cue100.py','flight106.py',
          'catalog_raw.py','assembly106.py','assembly103.py','run_remaining.py','series.py','narrate.py')
INPUT=P/'trials/114-camera-source-v1.json'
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
    require(114 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(114)
            and not (O/'114').exists() and not (P/'delivery/114.json').exists(),'Check 114 scope')
    job,rows,_=clock.build(*clock.recordings())
    timeline=clock.path(job)
    require(read(timeline)==job and job['frames']==6005 and len(rows)==1663,'Timing changed')
    cfg,paths,trace,frames=pilot.inputs()
    key,old,settings,_=tank.prepare()
    require(cfg==old and key==pilot.pilot.KEY and len(trace)==284,'Pilot changed')
    require(all(sha(R/k)==h for k,h in cfg['assets'].items()),'Asset change')
    missing,layout=separate(rows,list(score.pilot()))
    require(len(missing)==1521,'Check number of poses')
    data=''.join(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n' for r in missing).encode()
    meta=dict(n=114,plan=clock.PLAN,gate=clock.GATE,voice=clock.VOICE,timing=sha(timeline),
              timingPath=timeline.name,programs={k:sha(P/k) for k in PROGRAMS},pilot=key,inputs=cfg,
              count=len(missing),reused=len(frames),all=len(rows),layout=layout,
              score=sha256(data).hexdigest(),entry='Yamyam114.Tank114.Run',localReviewOnly=True,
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
    tank.record(attempt,meta)
    log=folder.with_suffix('.log')
    cmd=[meta['inputs']['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/tank.unity),
         '-executeMethod',meta['entry'],'-giCustomCacheLocation',cache,'-logFile',str(log)]
    print('Unity tank',folder.name,meta['count'],'additional poses',flush=True)
    proc=subprocess.Popen(cmd,env=dict(os.environ,TANK114_KEY=folder.name.split('-')[-1]),cwd=R,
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
    pairs=tank.lines(folder/'trace.jsonl')
    pilot.pilot.checks114.compare_paths(tank.lines(folder/'paths.jsonl'))
    _,flags=pilot.pilot.inspect_trace(rows,pairs)
    hashes={name:sha(folder/name)for name in ('done.txt','paths.jsonl','trace.jsonl','shell.txt')}
    proof=dict(inputs=sha(attempt),logs=hashes,traceCount=len(pairs),flags=flags,
               frames={p.name:sha(p) for p in sorted(folder.glob('*.png'))},visualReview=False,
               humanApproved=False,accepted=False)
    tank.record(ROOT/(folder.name+'-native.json'),proof)
    print('Complete',len(pairs),'trace entries, coverage flags',len(flags),flush=True)


def idle(g):
    return (slot.base.permitted(g) and not any(p!=ACTIVE for p in W.glob('*worker.json'))
            and not g.LEASE.exists() and not read(queue.session)['child'] and not read(queue.state)['job']
            and not (R/tank.unity/'Temp/UnityLockfile').exists()
            and not any(p!=queue.session for p in W.glob('*-session.json'))
            and not g.busy_reason())


def once(key):
    k,meta,settings,data=checked(key)
    folder=W/('tank114-'+k)
    attempt=ROOT/(folder.name+'-attempt.json')
    require(not attempt.exists() and not list(W.glob(folder.name+'*')),'Inspect existing work')
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while slot.base.permitted(g):
            if (W/'voice113-wait.json').exists() or list(queue.ready(113)) or not slot.clear(g):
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
                with reserve('tank114-camera'):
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
        raise SystemExit('Use --once with signed 114 camera source SHA')
