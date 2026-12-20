"""Verify the two rail views using a separate capture. Preserve the original launch."""
from pathlib import Path
import subprocess
import sys
import time

import lab_studies as lab
import pilot124_v2
from series import Q, R, W, P, guard, read, sha, store

WAIT=W/'fix124-wait.json'
ACTIVE=W/'fix124-worker.json'
BEFORE=('lab-studies','assembly103','teaching103','localview','reboard100','pivot119','voice106','recover-lab','paired103')
ORIGINAL={124:'79242be56834dc577803847faf6870568bdd539b7c250c21aa153278d0f65cee'}
assembly=lab.prior.earlier.assembly


def prepare(n):
    if not __debug__ or n not in ORIGINAL or sha(P/'lab_studies.py')!='7764491cbf675c36c6304679849bc3222ff3297373320e8393964ba4bd05260c':
        raise ValueError('Unexpected lab scope')
    lab.prior.earlier.inputs(n)
    if assembly.queue.sibling_exists(n) or (P/f'delivery/{n}.json').exists():
        raise ValueError('Check the other edition')
    kind='pilot'
    old,=(j for j in lab.jobs() if j['n']==n and j['kind']==kind)
    prior=lab.marker(old)
    assert sha(prior)==ORIGINAL[n] and read(prior)['job']==old
    old_key='rail124-855c4fcd12491466'
    assert old['key']==old_key
    assert sha(Q/'124'/(old_key+'-attempt.json'))=='fc63b0edc1d974bb442afb6ffb3ea9104e4e476e2750188bc00138649e4be045'
    assert sha(W/(old_key+'.log'))=='7014551092f60ddfbe4abf3bd7a1c8652793d35395328374ab57d7e3f9d13505'
    assert not any((W/old_key).glob('*.png')) and not (W/old_key/'done.txt').exists()
    script=P/'pilot124_v2.py'
    assert sha(script)=='55814f5056001aacb5442ff0873988be6cb497fb7ace72ca3471ca51f69a2af6'
    key,cfg,_,_=pilot124_v2.prepare()
    assert key=='0d9c5939118fe089' and cfg['count']==263 and not cfg['gameplayIncluded']
    job=dict(old,key=pilot124_v2.PREFIX+key,count=cfg['count'])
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
            marker=Q/str(n)/('rail-recovery-'+key[:16]+'.json')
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
