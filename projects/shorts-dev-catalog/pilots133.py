"""Run only calibrated 117/118 retakes and 133–138 pilots in the active catalog."""
import importlib
from pathlib import Path
import subprocess
import sys
import time

import fleet_queue
from series import P, R, W, guard, read, sha, store


prior = fleet_queue.earlier
queue = prior.queue
wait = W/'pilots133-wait.json'
active = W/'pilots133-worker.json'


SHOTS={
    117:('exposure117-v3','f01d932f99eff297',134),
    118:('desk118-v2','4a6c5f42f6da7450',208),
    133:('parcel133','2370097eaec117f1',196),
    134:('press134','5b3c023e39e9b4b8',223),
    135:('canal135','8b45cf6558947f4c',215),
    136:('chime136','abdb4d0b23cd3513',179),
    137:('echo137','26812d086d012c94',202),
    138:('atlas138','aac21177a7433709',201),
}
REVISIONS={117:'pilot117_v3',118:'pilot118_v2'}


def prepare(n,key):
    if not __debug__ or n not in SHOTS or key!=SHOTS[n][1]:
        raise ValueError('Unexpected experiment')
    prior.labs.prior.earlier.inputs(n)
    module=importlib.import_module(REVISIONS.get(n, f'pilot{n}'))
    actual,cfg,_,_=module.prepare()
    if actual!=key or cfg['count']!=SHOTS[n][2] or cfg['gameFootageReviewed' if n==118 else 'gameplayIncluded'] is not False:
        raise ValueError('Inspect pilot and count')
    prefix=SHOTS[n][0]+'-'+key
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
        with prior.launch_file(job).with_suffix('.log').open('xb') as logfile:
            child=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',P/(job['entry']+'.py'),'pilot'],
                               cwd=R,stdout=logfile,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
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


def ready(g):
    return (not any((W/(name+'-wait.json')).exists() for name in
                    ('walk','aisle128','harbour','retry-pilots','checkcolour100','staged100','deliver100',
                     'field-work','assembly103','teaching103','voice106','flights'))
            and not fleet_queue.WAIT.exists() and not prior.WAIT.exists() and prior.idle(g))


def follow():
    g=guard()
    ticket=g.SingleWorker(path=wait)
    ticket.acquire()
    try:
        for n,(_,key,_) in SHOTS.items():
            try:
                job=prepare(n,key)
            except (ValueError,AssertionError,OSError) as exc:
                print('Inspect evidence',n,type(exc).__name__,flush=True)
                continue
            while prior.allowed(g):
                if prior.started(job):
                    break
                if ready(g):
                    try:
                        if launch(g,job):
                            break
                    except (ValueError,AssertionError,RuntimeError) as exc:
                        if not prior.launch_file(job).exists():
                            raise
                        print('Inspect retained capture',n,str(exc),flush=True)
                        break
                time.sleep(15)
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once',sha(Path(__file__))]:
        follow()
    elif not sys.argv[1:]:
        for n,(_,key,_) in SHOTS.items():
            job=prepare(n,key)
            print(job['key'],job['count'],'already started',prior.started(job),flush=True)
    else:
        raise SystemExit('Expected --once and the reviewed script hash')
