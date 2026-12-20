"""Run two corrected checks under the existing production guards on this machine."""
from pathlib import Path
import sys
import time
import corrections as prior
import pilot113_v2 as basin
import pilot114_v2 as tank
from series import W, P, Q, R, read, sha, guard, store, reserve

ACTIVE=W/'retry-pilots-worker.json'
WAIT=W/'retry-pilots-wait.json'
MANIFEST=P/'trials/113-114-capture-checks.json'
NAMES={113:'basin113-v2-d7abb4f22109fe1c',114:'tank114-725054557941cc80-v2'}
QUEUE=prior.queue


def check(n,fingerprint):
    if not __debug__ or sha(MANIFEST)!=fingerprint or n not in NAMES:
        raise ValueError('Review study inputs')
    pins=read(MANIFEST)['programs']
    assert all(sha(P/key)==v for key,v in pins.items())
    prior.labs.prior.earlier.inputs(n)
    if n==113:
        key,cfg,_,_=basin.prepare()
        assert basin.PREFIX+key==NAMES[n] and cfg['count']==179
    else:
        cfg,paths,trace=tank.prepare()
        assert tank.PREFIX==NAMES[n] and cfg['count']==142
        assert len(trace)==284 and len(paths)==5
    root=Q/str(n)
    return root/(NAMES[n]+'-check.json'), root/('start-'+NAMES[n]+'.json')


def started(n,proof,stamp):
    prefix=NAMES[n]
    return bool(stamp.exists() or any(proof.parent.glob(prefix+'*')) or any(W.glob(prefix+'*')))


def allowed(g):
    return (prior.allowed(g) and not g.LEASE.exists() and
            not any(f!=ACTIVE for f in W.glob('*worker.json')) and
            not any(f!=QUEUE.session for f in W.glob('*-session.json')) and
            not (R/'unity/VideoEditing/Temp/UnityLockfile').exists() and
            read(QUEUE.state)['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
            and not g.busy_reason())


def launch(n,fingerprint,g):
    worker=g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        proof,stamp=check(n,fingerprint)
        if started(n,proof,stamp):
            return True
        if not allowed(g):
            return False
        store(stamp,dict(n=n,source=fingerprint,runner=sha(Path(__file__)),at=time.time()))
        print(time.ctime(),'Starting',n,flush=True)
        if n==113:
            basin.capture()
            with reserve('basin113-verify-v2'):
                file,doc=basin.verify()
        else:
            with reserve('tank114-verify-v2'):
                file,doc=tank.verify()
        assert file==proof and not doc['flags'] and not doc['humanApproved']
        assert len(doc['frames'])=={113:179,114:142}[n]
        assert all(sha(proof.parent/k)==v for k,v in doc['sheets'].items())
        print(time.ctime(),n,sha(proof),flush=True)
        return True
    finally:
        worker.close()


def run(fingerprint):
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        for n in (114,113):
            proof,stamp=check(n,fingerprint)
            while prior.allowed(g):
                if started(n,proof,stamp):
                    break
                busy=any((W/(key+'-wait.json')).exists() for key in
                         ('paired100','assembly103','voice106','corrections','fleet','walk','harbour','aisle128'))
                if not busy and prior.idle(g):
                    try:
                        if launch(n,fingerprint,g):
                            break
                    except (ValueError,RuntimeError,AssertionError,OSError) as error:
                        print(time.ctime(),'Inspect',n,type(error).__name__,flush=True)
                        break
                time.sleep(13)
            else:
                return
    finally:
        wait.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        for n in NAMES:
            print(n,NAMES[n],started(n,*check(n,sha(MANIFEST))))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        run(sys.argv[2])
    else:
        raise SystemExit('Run without arguments or --once followed by the study digest')
