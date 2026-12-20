"""A single pass over the fleet pilot and the 0 A.D. source, in the catalog session."""
from pathlib import Path
import subprocess
import sys
import time
from series import P, W, Q, R, guard, read, sha, store
import corrections as earlier
import inspect_depot

WAIT=W/'fleet-wait.json'
ACTIVE=W/'fleet-worker.json'
STUDY=P/'trials/126-127-fleet.json'
PIN='9fcd2a2db34e99d2eb7dcd304393043c5d8bf69d004f2f3f21eb57e0d548513b'


def jobs():
    if not __debug__ or sha(STUDY)!=PIN:
        raise ValueError('Check the reviewed fleet jobs')
    manifest=read(STUDY)
    assert all(sha(P/f)==v for f,v in manifest['files'].items())
    assert [j['n'] for j in manifest['jobs']]==[126,127]
    return manifest['jobs']


def prepare(job):
    assert job in jobs()
    n=job['n']
    earlier.labs.prior.earlier.inputs(n)
    path=earlier.evidence(job)
    if n==126:
        import pilot126
        key,cfg,_,_=pilot126.prepare()
        assert job['key'].endswith('-'+key) and cfg['count']==job['count']
        assert path.name==job['key']+'-check.json'
        return [P/'pilot126.py','pilot']
    identity,requests=inspect_depot.prepare(n)
    assert inspect_depot.output(identity)==path and len(requests)==job['count']
    return [P/'inspect_depot.py',str(n),'--extract']


def once(g,job):
    worker=g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        args=prepare(job)
        if earlier.started(job) or not earlier.allowed(g):return True
        if (read(earlier.queue.state)['mode'] not in ('waiting-for-current-worker','waiting-for-verified-inputs')
                or any(p!=ACTIVE for p in W.glob('*worker.json'))
                or any(p!=earlier.queue.session for p in W.glob('*-session.json'))
                or g.LEASE.exists() or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                or g.busy_reason()):return False
        store(earlier.launch_file(job),dict(job=job,driver=sha(Path(__file__)),inputs=PIN,at=time.time()))
        child=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',*args],
                               cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(child.pid),episode=job['n'],step=job['kind'])
        finally:
            code=child.wait()
        worker.update(child=None)
        if code:raise RuntimeError('Inspect first run')
        print(time.ctime(),job['n'],earlier.validate(job),flush=True)
        return True
    finally:
        worker.close()


def follow():
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for job in jobs():
            while earlier.allowed(g):
                if earlier.started(job):break
                if not earlier.WAIT.exists() and earlier.idle(g):
                    try:
                        if once(g,job):break
                    except (ValueError,RuntimeError,OSError,AssertionError) as issue:
                        print('Inspect',job['n'],type(issue).__name__,flush=True)
                        break
                time.sleep(15)
            else:return
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:follow()
    elif not sys.argv[1:]:
        for j in jobs():
            print(j['n'],earlier.started(j),prepare(j)[0].name)
    else:raise SystemExit('Use no arguments or --once')
