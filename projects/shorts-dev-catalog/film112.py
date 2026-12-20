"""One guarded Unity job for the mine, retaining identical stone-only pilot shots."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import assembly106 as jobs
import clock112
import flight112 as f
import pilot112 as pilot
from flight112 import ROOT,require,close
from series import D,O,P,R,W,disk,guard,read,reserve,sha

WAIT=W/'film112-wait.json'
ACTIVE=W/'film112-worker.json'
GATE_SHA='ae19e9978bc0b6499742059eaff08a08c847ce3879c01ea7514b206d8eff708d'
SOURCES=('film112.py','test_film112.py','clock112.py','flight112.py','test_clock112.py',
         'catalog_raw.py','catalog_voice.py','close112.py','pilot112.py','take112.py','score112.py',
         'guide112_v2.py','checks112.py','mine112.py','pickup112.py','series.py','assembly106.py')
TARGET=pilot.editor/close.take.TARGET


def review():
    gate=f.checked(f.GATE,GATE_SHA)
    plan,voice,_,_,parts,issues=f.recording()
    f.raw.verify_copy(112,gate,voice,parts)
    job=clock112.packets()
    require(gate['acceptedRaw'] and gate['listened'] and not gate['holds'] and not gate['humanApproved']
            and gate['retakes']==f.pickup.IDS and gate['reused']==49 and gate['flags']==issues
            and gate['reviewed']==list(range(1,56)) and gate['originalListening']==f.FIRST
            and gate['samples']==voice['samples'] and gate['receipt']==sha(f.pickup.DONE)
            and all(job[k]==gate[k] for k in ('voice','plan','audit','nativeImages','frames','scoreSha',
                    'engineFrames','gameFrames','uniqueGameFrames'))
            and set(map(int,issues))<=set(gate['additionalChecks']),'Check listening gate')
    path=clock112.path(job)
    require(path.name==gate['timingPath'] and f.checked(path,gate['timing'])==job
            and sha(W/job['score'])==job['scoreSha'],'Changed timing')
    return job


def partition(rows,samples):
    # V2 brightens the pickaxe shaft. Only the isolated stone pair has no tool.
    keep={close.key(r):i for i,r in enumerate(samples) if r['mode']==3}
    origins=[]
    fresh=[]
    for row in rows:
        k=close.key(row)
        if k in keep:
            i=keep.pop(k)
            require(samples[i]==row and row['mode']==3,'Pilot pose mismatch')
            origins.append(('pilot',i))
        else:
            origins.append(('new',len(fresh)))
            fresh.append(row)
    require(not keep and len(fresh)==1538 and len(origins)==1547,'Missing mine poses')
    return origins,fresh


def prepare():
    queue=jobs.base.queue
    require(__debug__ and 112 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(112)
            and not (P/'delivery/112.json').exists() and not (O/'112').exists(),'Check scope')
    job=review()
    original,code,data,rows=f.capture_inputs()
    require(job['cameraSource']==f.digest(code) and f.digest(data)==job['scoreSha'],'Wrong camera')
    _,cfg,settings,_=pilot.prepare()
    report=f.checked(close.guide.CHECK,close.guide.CHECK_SHA)
    require(cfg==report['inputs'] and not report['flags'] and sha(close.guide.SOURCE/'trace.jsonl')==report['trace'],
            'Pilot camera changed')
    origins,fresh=partition(rows,list(close.score.pilot()))
    raw=''.join(json.dumps(s,separators=(',',':'),allow_nan=False)+'\n' for s in fresh).encode()
    spec=dict(source=job['cameraSource'],score=job['scoreSha'],newFrames=f.digest(raw),count=len(fresh),
              gate=GATE_SHA,trial=sha(P/'trials/112.json'),timing=sha(clock112.path(job)),pilot=close.guide.CHECK_SHA,
              first=original,programs={n:sha(P/n)for n in SOURCES},settings=f.digest(settings),
              engine=cfg['engine'],inputs=cfg['seeds'])
    key=f.digest(json.dumps(spec,sort_keys=True).encode())[:16]
    target=W/('mine-take112-'+key)
    require(target.resolve().parent==W.resolve() and (not TARGET.exists() or sha(TARGET)==spec['source']),
            'Check staging location and existing editor class')
    return spec,target,settings,raw,code,origins


def capture(worker,payload):
    spec,path,settings,raw,code,_=payload
    start=ROOT/(path.name+'-start.json')
    require(not start.exists() and not any(W.glob(path.name+'*')),'Inspect previous launch')
    with reserve('mine112-contrast-and-return'):
        require(not (R/pilot.unity/'Temp/UnityLockfile').exists() and jobs.base.permitted(guard())
                and read(ACTIVE)==worker.record and prepare()==payload,'Check worker and source')
        cache=json.loads(subprocess.check_output(
            ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))['unityGiCache']
        require(Path(cache).resolve().is_relative_to(D.resolve()),'Wrong cache')
        pilot.write_once(TARGET,code)
        pilot.write_once(path.with_suffix('.txt'),settings)
        pilot.write_once(path.with_suffix('.jsonl'),raw)
        bank=path.with_suffix('.inputs')
        bank.mkdir()
        for name,source in pilot.seeds().items():
            require(f.digest(source)==spec['inputs'][name],'Wrong terrain')
            pilot.write_once(bank/name,source)
        pilot.record(start,spec)
        log=path.with_suffix('.log')
        require(not (R/pilot.unity/'Temp/UnityLockfile').exists() and sha(TARGET)==spec['source']
                and jobs.base.permitted(guard()),'Unity occupied or source changed')
        cmd=[spec['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/pilot.unity),
             '-executeMethod','Yamyam112.MineTake112.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
        print('Recording',path,spec['count'],flush=True)
        proc=subprocess.Popen(cmd,env=dict(os.environ,MINE112_TAKE_KEY=path.name[-16:]),cwd=R,
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                              creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=guard().identity(proc.pid))
        finally:
            rc=proc.wait()
        if rc:
            raise RuntimeError(('Check Unity output',rc,log))
        require((path/'done.txt').read_text('utf8').strip()==f"{spec['engine']['version']} {spec['count']}"
                and len(list(path.glob('*.png')))==spec['count'],'Incomplete camera pair')
        print('Captured. Inspect the trace, contrast and motion before editing.',flush=True)


def once(key):
    payload=prepare()
    require(payload[1].name=='mine-take112-'+key and not payload[1].exists(),'Check capture key')
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while jobs.base.permitted(g):
            if not jobs.clear(g):
                time.sleep(13)
                continue
            worker=g.SingleWorker(path=ACTIVE)
            worker.acquire()
            try:
                if (not any(p!=ACTIVE for p in W.glob('*worker.json')) and not g.LEASE.exists()
                        and not g.busy_reason() and jobs.base.permitted(g) and prepare()==payload):
                    disk()
                    capture(worker,payload)
                    return
            finally:
                worker.close()
            time.sleep(5)
        raise RuntimeError('Check pause')
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        spec,path,*_=prepare()
        print(path,spec['count'])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Use no arguments to inspect or --once with the capture key')
