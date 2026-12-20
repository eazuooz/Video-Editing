"""Reproject the existing 119 physical archive and inspect only the visual correction."""
from pathlib import Path
import subprocess
import sys
import time

import lab_studies as lab
import pilot119_v3 as rig
import pivot119
from series import Q, R, W, P, guard, read, sha, store

WAIT=W/'fit119-wait.json'
ACTIVE=W/'fit119-worker.json'
BEFORE=('lab-studies','assembly103','teaching103','localview','reboard100','pivot119','voice106','recover-lab','paired103','fix124')
ORIGINAL={119:'47882ef8590820fb0be45a9a97b7e6c266480b9147be8ef340cf42d3c2a657ef'}
assembly=lab.prior.earlier.assembly


def prepare(n):
    if not __debug__ or n not in ORIGINAL or sha(P/'lab_studies.py')!='7764491cbf675c36c6304679849bc3222ff3297373320e8393964ba4bd05260c':
        raise ValueError('Unexpected lab scope')
    lab.prior.earlier.inputs(n)
    if assembly.queue.sibling_exists(n) or (P/f'delivery/{n}.json').exists():
        raise ValueError('Check the other edition')
    old,=(j for j in pivot119.jobs() if j['n']==n and j['kind']=='pilot')
    prior=pivot119.marker(old)
    assert sha(prior)==ORIGINAL[n] and read(prior)['job']==old
    assert old['key']=='impact119-df76aad4a9adc55d'
    review=read(P/'trials/119-native-sample-review-v2.json')
    assert review['check']==sha(Q/'119'/(old['key']+'-check.json'))==rig.PIN
    assert review['version']==sha(P/review['rewordedDraft'])=='b5b9d056ca34f999c0ca63e1d8112c046f8e98efa5e58ad1a30e74f47d10e9f9'
    script=P/'pilot119_v3.py'
    assert sha(script)=='5fb8181a119f34d188ee49d2a6f5d7eb6ca672e909ef1b012dedf9bffb7e3a76'
    key,cfg,_,_=rig.prepare()
    assert key=='1802c4f145d92800' and cfg['count']==208 and not cfg['gameplayIncluded']
    job=dict(old,key=rig.PREFIX+key,count=cfg['count'])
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
            review=read(dest)
            original=read(Q/'119/impact119-df76aad4a9adc55d-check.json')
            assert review['sourceReceipt']==rig.PIN and review['sourceTrialsReused']
            assert review['observed']==original['observed'] and len(review['observed']['flags'])==2
            assert len(review['frames'])==208 and len(review['checks'])==208
            assert not review['flags'] and review['phoneWidth']==375 and review['sampledOnly']
            assert not review['finalCapture'] and not review['humanApproved'] and not review['visualReview']
            assert all(sha(dest.parent/k)==v for k,v in review['sheets'].items())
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
            marker=Q/str(n)/('fit-recovery-'+key[:16]+'.json')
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
