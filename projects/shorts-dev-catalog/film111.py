"""Film new poses of the locked concertina experiment. Keep pilot files immutable."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time

import assembly100
import lock111
import run_remaining as queue
import score111 as score
import voice106
from series import D, O, P, Q, R, W, disk, guard, read, reserve, sha

pilot=score.pilot
ROOT=Q/'111'
WAIT=W/'film111-wait.json'
ACTIVE=W/'film111-worker.json'
SCORE='3c0aa0d1565d44859e47ce6e08e3e1d8d80eb05aedb52c3d541c08ee369e4d7a'
LOCK='0e8d9e9a6247799af0c701226917f81839f8514a4fbaf60e11a10a406037a6f4'
VOICE='5dd8273893f6c7035d10253c808275e9dc688747cb46a0b96592a1d1916026d5'


def scope():
    if not __debug__ or sha(lock111.PLAN)!=score.PLAN or sha(P/'score111.py')!=SCORE or sha(P/'lock111.py')!=LOCK:
        raise ValueError('Check motion or speech plan')
    if 111 not in queue.scope_check(read(O/'status.json')) or queue.sibling_exists(111):
        raise ValueError('Check the project scope')
    if (P/'delivery/111.json').exists() or (O/'111').exists():
        raise FileExistsError('Check local output')
    author=lock111.pinned(P/'trials/111-voice-source-v1.json',VOICE)
    assert author['plan']==score.PLAN and sha(lock111.TRIAL)==author['trial']
    assert author['bridge']==sha(lock111.BRIDGE)
    assert all(sha(P/k)==v for k,v in author['programs'].items())


def prepare():
    scope()
    key,cfg,settings,_=pilot.prepare()
    assert key=='08c4df85bdbcae95' and cfg==read(lock111.PROOF)['inputs']
    assert sha(lock111.PROOF)==read(lock111.REVIEW)['pilot'] and sha(lock111.REVIEW)==lock111.PIN
    docs=lock111.documents(lock111.PIN)
    assert all(sha(p)==lock111.digest(d) for p,d in docs.items())
    assert all(sha(pilot.editor/k)==h for k,h in cfg['unity'].items())
    poses,fresh,links=score.split()
    assert (len(poses),len(fresh))==(944,877)
    raw=''.join(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n' for row in fresh).encode()
    take=dict(cfg,plan=score.PLAN,driver=sha(Path(__file__)),timeline=SCORE,pilotSource=cfg['driver'],
              pilot=sha(lock111.PROOF),study=lock111.PIN,gameFootageReviewed=True,
              score=pilot.digest(raw),count=len(fresh),combined=len(poses),links=[list(link) for link in links])
    key=pilot.digest(json.dumps(take,sort_keys=True).encode())[:16]
    folder=W/('concertina111-v2-'+key)
    assert key!='08c4df85bdbcae95' and folder.resolve()==folder
    return key,folder,take,settings,raw


def vacant(folder):
    return (not list(W.glob(folder.name+'*')) and not list(ROOT.glob(folder.name+'*')))


def acquire(job,g,session):
    key,folder,take,settings,raw=job
    editor=R/pilot.unity
    ticket=g.SingleWorker(path=ACTIVE)
    ticket.acquire()
    try:
        if (read(queue.session)['child'] or voice106.session(g)!=session or g.LEASE.exists()
                or any(p!=ACTIVE for p in W.glob('*worker.json')) or (editor/'Temp/UnityLockfile').exists()
                or g.busy_reason()):
            return False
        with reserve('concertina111-two-cameras'):
            if not vacant(folder) or prepare()!=job:
                raise ValueError('New capture or changed camera score')
            config=json.loads(subprocess.check_output(
                ['node','scripts/production-storage.cjs','--job',P.name,'v1'],cwd=R))
            cache=config['unityGiCache']
            assert Path(cache).resolve().is_relative_to(D.resolve())
            assert voice106.session(g)==session and not read(queue.session)['child']
            assert not (editor/'Temp/UnityLockfile').exists()
            pilot.write_once(folder.with_suffix('.txt'),settings)
            pilot.write_once(folder.with_suffix('.jsonl'),raw)
            pilot.once(ROOT/(folder.name+'-attempt.json'),take)
            cmd=[take['engine']['editor'],'-batchmode','-quit','-projectPath',str(editor),
                 '-executeMethod',take['entry'],'-giCustomCacheLocation',cache,'-logFile',str(folder.with_suffix('.log'))]
            print('New native poses',take['count'],'reuse',len(take['links'])-take['count'],key,flush=True)
            process=subprocess.Popen(cmd,env=dict(os.environ,CONCERTINA111_V2_KEY=key),cwd=R,
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                ticket.update(child=g.identity(process.pid))
            finally:
                code=process.wait()
            if code or not (folder/'done.txt').is_file():
                raise RuntimeError(('Review Unity log',code,folder.name))
            assert len(list(folder.glob('*.png')))==take['count']
            print('Camera output',folder,sha(folder/'trace.jsonl'),flush=True)
            return True
    finally:
        ticket.close()


def once(pin):
    job=prepare()
    if pin!=job[0] or not vacant(job[1]):
        raise ValueError('Check existing inputs before running')
    g=guard()
    session=voice106.session(g)
    disk()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        end=time.monotonic()+21600
        while time.monotonic()<end and assembly100.permitted(g):
            if voice106.session(g)!=session or not vacant(job[1]):
                raise RuntimeError('Check the queue or existing output')
            if assembly100.studies.idle(g) and not (W/'voice111-wait.json').exists():
                if acquire(job,g,session):
                    return
            time.sleep(10)
        raise RuntimeError('Check the session and resources')
    finally:
        ticket.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        key,folder,take,_,_=prepare()
        print(key,take['count'],take['combined'],vacant(folder))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Check without arguments, otherwise --once and the reviewed identity')
