"""Wait inside the active catalog session and launch a named pilot once."""
import importlib
from pathlib import Path
import re
import subprocess
import sys
import time

import fleet_queue
from series import P, R, W, guard, read, sha, store


prior = fleet_queue.earlier
queue = prior.queue
wait = W/'walk-wait.json'
active = W/'walk-worker.json'


def prepare(n,key):
    if not __debug__ or n!=128 or not re.fullmatch('[0-9a-f]{16}',key):
        raise ValueError('Unexpected pilot')
    prior.labs.prior.earlier.inputs(n)
    module=importlib.import_module(f'pilot{n}')
    actual,cfg,_,_=module.prepare()
    if actual!=key or cfg['count']!=217 or cfg['gameplayIncluded']:
        raise ValueError('Inspect changed pilot')
    prefix='walk128-'+key
    return dict(n=n,kind='pilot',entry=module.__name__,key=prefix,
                proof=prefix+'-check.json',count=cfg['count'])


def launch(g,job):
    ticket=g.SingleWorker(path=active)
    ticket.acquire()
    try:
        if prior.started(job) or not prior.allowed(g):
            return True
        if (read(queue.state)['mode'] not in ('waiting-for-current-worker','waiting-for-verified-inputs')
                or any(p!=active for p in W.glob('*worker.json'))
                or any(p!=queue.session for p in W.glob('*-session.json'))
                or g.LEASE.exists() or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                or g.busy_reason()):
            return False
        n=job['n']
        assert job==prepare(n,job['key'].split('-')[-1])
        if prior.started(job) or not prior.allowed(g):
            return True
        store(prior.launch_file(job),dict(job=job,source=sha(Path(__file__)),at=time.time()))
        child=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',P/(job['entry']+'.py'),'pilot'],
                               cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            ticket.update(child=g.identity(child.pid),episode=n,step=job['kind'])
        finally:
            code=child.wait()
        ticket.update(child=None)
        if code:
            raise RuntimeError('Inspect pilot log and retain captured frames')
        print(time.ctime(),n,prior.validate(job),flush=True)
        return True
    finally:
        ticket.close()


def follow(n,key):
    job=prepare(n,key)
    g=guard()
    ticket=g.SingleWorker(path=wait)
    ticket.acquire()
    try:
        while prior.allowed(g):
            if prior.started(job):
                return
            if (not (W/'aisle128-wait.json').exists() and not (W/'harbour-wait.json').exists()
                    and not fleet_queue.WAIT.exists() and not prior.WAIT.exists()
                    and prior.idle(g) and launch(g,job)):
                return
            time.sleep(15)
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--once':
        follow(128,sys.argv[2])
    elif len(sys.argv)==2:
        job=prepare(128,sys.argv[1])
        print(job['key'],job['count'],'already started',prior.started(job))
    else:
        raise SystemExit('Expected [--once] pilot key')
