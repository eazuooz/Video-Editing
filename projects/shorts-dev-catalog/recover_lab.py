"""Isolate the two interrupted lab jobs. Preserve every original attempt."""
from pathlib import Path
import subprocess
import sys
import time

import lab_studies as lab
from revision121 import pilot121_v2
from series import Q, R, W, P, guard, read, sha, store

WAIT=W/'recover-lab-wait.json'
ACTIVE=W/'recover-lab-worker.json'
BEFORE=('lab-studies','assembly103','teaching103','localview','reboard100','pivot119','voice106')
ORIGINAL={
    121:'d6a29902854011f41c83c6df6e3d22b40506b47b7eb8a97584347cf4784e7e38',
    123:'1257fc6c60e69b69488aaf3b7bdf8cc252af716cc1a94f9e16066d2a2bb3ce37'
}
assembly=lab.prior.earlier.assembly


def prepare(n):
    if not __debug__ or n not in ORIGINAL or sha(P/'lab_studies.py')!='7764491cbf675c36c6304679849bc3222ff3297373320e8393964ba4bd05260c':
        raise ValueError('Unexpected lab scope')
    lab.prior.earlier.inputs(n)
    if assembly.queue.sibling_exists(n) or (P/f'delivery/{n}.json').exists():
        raise ValueError('Check the other edition')
    kind='pilot' if n==121 else 'clip'
    old,=(j for j in lab.jobs() if j['n']==n and j['kind']==kind)
    prior=lab.marker(old)
    assert sha(prior)==ORIGINAL[n] and read(prior)['job']==old
    if n==123:
        args,output=lab.prepare(old)
        assert old['key']=='field-dbac1396cd6d335a' and sha(args[0])=='c27a238a63581aa310585cdafd444ad3d346c11eb531ed8f170a8497f06770fb'
        if output.parent.exists():
            raise FileExistsError(output.parent)
        return old,args,output
    script=P/'revision121/pilot121_v2.py'
    assert sha(script)=='ae1812c665b2e4f580cd5fbc942e142fff64ea7d71ba4b0ad1927a94188ef90d'
    key,cfg,_,_=pilot121_v2.prepare()
    assert key=='b4f491e31800acdc' and cfg['count']==249
    job=dict(old,key=pilot121_v2.PREFIX+key,count=cfg['count'])
    root=Q/str(n)
    if any(folder for base in (W,root) for folder in base.glob(job['key']+'*')):
        raise FileExistsError(job['key'])
    return job,[script,'pilot'],root/(job['key']+'-check.json')


def available(g):
    return not any((W/(key+'-wait.json')).exists() for key in BEFORE) and lab.idle(g)


def one(n,key,g,marker):
    worker=g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        job,args,dest=prepare(n)
        if any(p!=ACTIVE for p in W.glob('*worker.json')) or g.LEASE.exists() or g.busy_reason():
            return False
        if not assembly.permitted(g) or (R/'unity/VideoEditing/Temp/UnityLockfile').exists():
            return False
        assert read(assembly.queue.state)['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
        assert sha(Path(__file__))==key and not marker.exists() and not dest.exists()
        store(marker,dict(source=key,job=job,previous=ORIGINAL[n],at=time.time()))
        with marker.with_suffix('.log').open('xb') as log:
            p=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',*args],cwd=R,
                stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                worker.update(episode=n,step=job['kind'],child=g.identity(p.pid))
            finally:
                status=p.wait()
        worker.update(child=None)
        if status==0:
            lab.validate(job,dest,read(dest))
        store(marker.with_suffix('.result.json'),dict(launch=sha(marker),exitCode=status,
            output=sha(dest) if status==0 else None,log=sha(marker.with_suffix('.log'))))
        print(n,status,dest.name,flush=True)
        return True
    finally:
        worker.close()


def run(key):
    g=guard()
    waiter=g.SingleWorker(path=WAIT)
    waiter.acquire()
    try:
        for n in ORIGINAL:
            marker=Q/str(n)/('lab-recovery-'+key[:16]+'.json')
            while assembly.permitted(g):
                if marker.exists() or available(g) and one(n,key,g,marker):
                    break
                time.sleep(18)
            else:
                return
    finally:
        waiter.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    if not sys.argv[1:]:
        print(key)
        for n in ORIGINAL:
            print(prepare(n)[0])
    elif sys.argv[1:]==['--once',key]:
        run(key)
    else:
        raise SystemExit('Use no arguments or --once with the file hash')
