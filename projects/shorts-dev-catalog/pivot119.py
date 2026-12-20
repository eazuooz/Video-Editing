"""Run the corrected pivot and the four measured gameplay windows, in order, once. No release, upload or schedule."""
from importlib import import_module
from pathlib import Path
import subprocess
import sys
import time

from series import W, P, Q, R, guard, read, sha, store
import field_work as prior
import inspect120 as clips

WAIT = W/'pivot119-wait.json'
ACTIVE = W/'pivot119-worker.json'
PROGRAMS = P/'trials/impact119-survey120-v1.json'
PIN = 'db366e6c0f57171ea745f2e11b7bb3fd0d8f5d2a3564ce8a54958fd1d42e943e'
PILOT = 'pilot'
CLIP = 'clip'


def jobs():
    if not __debug__ or sha(PROGRAMS)!=PIN:
        raise ValueError('Inputs changed or checks disabled')
    cfg = read(PROGRAMS)
    if not all(sha(P/path)==h for path,h in cfg['code'].items()):
        raise ValueError('Lab code changed')
    return cfg['jobs']


def marker(job):
    return Q/str(job['n'])/('pivot-'+job['kind']+'-launch.json')


def seen(job):
    root = Q/str(job['n'])
    if marker(job).exists():
        return True
    if job['kind']==PILOT:
        pattern=job['key']+'*'
        return any(W.glob(pattern)) or any(root.glob(pattern))
    return (root/job['key']).exists()


def prepare(job):
    n=job['n']
    prior.earlier.inputs(n)
    if job not in jobs():
        raise ValueError('Unexpected job')
    if job['kind']==PILOT:
        assert n==119
        name='pilot119_v2'
        key,cfg,_,_=import_module(name).prepare()
        assert job['key'].endswith('-'+key) and job['count']==cfg['count']
        return [P/(name+'.py'),PILOT], Q/str(n)/(job['key']+'-check.json')
    if job['kind']!=CLIP:
        raise ValueError('Unexpected action')
    identity,requests=clips.prepare(n)
    folder=clips.output(identity)
    assert folder.parent.name==job['key'] and len(requests)==job['count']
    return [P/'inspect120.py',str(n),'--extract'],folder


def validate(job,output,report):
    if job['kind']==PILOT:
        assert not report['flags'] and not report.get('observed',{}).get('flags')
        assert len(report['frames'])==job['count'] and report['phoneWidth']==375
        assert not report['humanApproved'] and not report['visualReview'] and not report['finalCapture']
        assert report['sheets'] and all(sha(output.parent/f)==v for f,v in report['sheets'].items())
    else:
        assert report['sourceRehashed'] and report['decoded'] and not report['selected']
        assert len(report['shots'])==job['count'] and not report['humanApproved']


def idle(g):
    earlier=prior.earlier
    return not any((W/(key+'-wait.json')).exists() for key in
                   ('deliver100','assembly103','localview','lab-studies')) and not prior.WAIT.exists() and not earlier.WAIT.exists() and earlier.ready(g)


def run_one(job,g):
    n=job['n']
    worker=g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        args,output=prepare(job)
        if seen(job) or not prior.earlier.assembly.permitted(g):
            return
        assert read(prior.earlier.queue.state)['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
        if g.busy_reason() or (R/'unity/VideoEditing/Temp/UnityLockfile').exists():
            return 'retry'
        if n==119:
            rec=read(Q/'119/pivot-recovery.json')
            hist=read(PROGRAMS)['history']
            assert rec['log']==hist['log'] and rec['attempt']==hist['attempt'] and rec['exclusiveOpen']
            assert rec['newSource']==sha(R/'unity/VideoEditing/Assets/Editor/ImpactLab119.cs')
            assert job['key']=='impact119-'+rec['pilotKey']
        start=marker(job)
        store(start,dict(job=job,at=time.time(),driver=sha(Path(__file__)),manifest=PIN))
        p=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',*args],cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(p.pid),episode=n,step=job['kind'])
        finally:
            code=p.wait()
        worker.update(child=None)
        if code:
            raise RuntimeError('Review failed trial before reuse')
        validate(job,output,read(output))
        print('Completed',n,job['kind'],sha(output),flush=True)
    finally:
        worker.close()


def follow():
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for job in jobs():
            while prior.earlier.assembly.permitted(g):
                if seen(job):
                    break
                if idle(g):
                    try:
                        if run_one(job,g)!='retry':
                            break
                    except (ValueError,AssertionError,RuntimeError,OSError) as err:
                        print('Inspect',job['n'],job['kind'],type(err).__name__,flush=True)
                        break
                time.sleep(16)
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:
        follow()
    elif not sys.argv[1:]:
        for job in jobs():
            prepare(job)
            print(job['n'],job['kind'],'recorded' if seen(job) else prepare(job)[1].name,flush=True)
    else:
        raise SystemExit('Use no options to inspect or --once for this finite queue')
