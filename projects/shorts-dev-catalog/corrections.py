"""Only the listed review inserts, corrected pilots and three footage studies.

Check all identities without a model or renderer by default. Re-entry never retries
an existing launch. Until the previous finite studies are over this process sleeps.
"""
from importlib import import_module
from pathlib import Path
import subprocess
import sys
import time

import lab_studies as labs
import inspect_crowd as source
from series import W, P, Q, R, guard, read, sha, store

STUDY = P/'trials/correction-inputs-v1.json'
PIN = 'a3a6b56634015060e1b9829d9bb141ffc99e57fe66c8bd9afe9c38c69baa3d6e'
WAIT = W/'corrections-wait.json'
ACTIVE = W/'corrections-worker.json'
queue = labs.prior.earlier.queue
allowed = labs.prior.earlier.assembly.permitted


def jobs():
    if not __debug__ or sha(STUDY)!=PIN:
        raise ValueError('Recheck correction manifest')
    doc=read(STUDY)
    if not all(sha(P/name)==sig for name,sig in doc['files'].items()):
        raise ValueError('Recheck correction program')
    return doc['jobs']


def evidence(job):
    return Q/str(job['n'])/job['proof']


def launch_file(job):
    return Q/str(job['n'])/('start-'+Path(job['proof']).parts[0].split('.')[0]+'.json')


def started(job):
    target=evidence(job)
    if launch_file(job).exists() or target.exists():
        return True
    if job['kind']=='pilot':
        return any(target.parent.glob(job['key']+'*')) or any(W.glob(job['key']+'*'))
    return target.parent.exists()


def prepare(job):
    n=job['n']
    if job not in jobs():
        raise ValueError('Unexpected correction')
    labs.prior.earlier.inputs(n)
    mod=import_module(job['entry'])
    expected=evidence(job)
    if job['kind']=='guide':
        assert mod.manifest_path()==expected and len(mod.checked_pilot())==job['count']
        args=['--save']
    elif job['kind']=='pilot':
        key,cfg,_,_=mod.prepare()
        assert cfg['count']==job['count'] and job['key'].endswith('-'+key)
        assert expected.name==job['key']+'-check.json'
        args=['pilot']
    else:
        assert mod is source and job['kind']=='frames'
        identity,cuts=mod.prepare(n)
        assert mod.output(identity)==expected and len(cuts)==job['count']
        args=[str(n),'--extract']
    return [P/(job['entry']+'.py'),*args]


def validate(job):
    target=evidence(job)
    doc=read(target)
    assert not doc['humanApproved']
    if job['kind']=='guide':
        assert import_module(job['entry']).verify_overview()==target
    elif job['kind']=='pilot':
        assert not doc['flags'] and not doc['visualReview'] and not doc['finalCapture']
        assert len(doc['frames'])==job['count'] and doc['sheets']
        assert all(sha(target.parent/f)==v for f,v in doc['sheets'].items())
    else:
        labs.validate(dict(job,kind='clip'),target,doc)
    return sha(target)


def idle(g):
    return not labs.WAIT.exists() and labs.idle(g)


def once(g,job):
    worker=g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        args=prepare(job)
        if started(job) or not allowed(g):
            return True
        if (read(queue.state)['mode'] not in ('waiting-for-current-worker','waiting-for-verified-inputs')
                or g.LEASE.exists() or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                or g.busy_reason()):
            return False
        store(launch_file(job),dict(job=job,driver=sha(Path(__file__)),inputs=PIN,at=time.time()))
        child=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',*args],
                               cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(child.pid),episode=job['n'],step=job['kind'])
        finally:
            code=child.wait()
        worker.update(child=None)
        if code:
            raise RuntimeError('Check failed study before a new version')
        print('Checked',job['n'],job['kind'],validate(job),flush=True)
        return True
    finally:
        worker.close()


def follow():
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        for job in jobs():
            while allowed(g):
                if started(job):
                    break
                if idle(g):
                    try:
                        if once(g,job):
                            break
                    except (AssertionError,ValueError,OSError,RuntimeError) as error:
                        print('Inspect',job['n'],job['kind'],type(error).__name__,flush=True)
                        break
                time.sleep(15)
            else:
                return
    finally:
        wait.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:
        follow()
    elif not sys.argv[1:]:
        for item in jobs():
            print(item['n'],item['kind'],'inspect existing files' if started(item) else prepare(item)[0].name)
    else:
        raise SystemExit('Use no arguments or --once')
