"""Wait for the existing 103 cut and add the teaching terms once, without starting an encode."""
from pathlib import Path
import sys
import subprocess
import time

import paired103
from series import P,W,R,read,sha,store,guard

assembly = paired103.assembly
STUDY = 'c80bb221848ade298b0e0c55495471fae0dd591453093d77f0b8633bdc0a012f'
WAIT = W/'teaching103-wait.json'
ACTIVE = W/'teaching103-worker.json'
START = assembly.ROOT/'teaching-preview-start.json'


def preflight():
    if not __debug__ or sha(paired103.STUDY)!=STUDY:
        raise ValueError('Check approved inputs')
    pins = paired103.sources()
    if START.exists() or (assembly.ROOT/'terms').exists():
        raise FileExistsError('Inspect prior teaching revision')
    return pins


def start(g, worker, key):
    pins = preflight()
    job = read(assembly.TIMING)
    prior = assembly.result(4,job,paired103.BASE)
    if prior is None:
        raise FileNotFoundError('Inspect 103 flight and assembly result')
    if not assembly.permitted(g) or sha(Path(__file__))!=key:
        return
    if (any(p!=ACTIVE for p in W.glob('*worker.json')) or g.LEASE.exists()
            or any(p!=assembly.queue.session for p in W.glob('*-session.json'))
            or read(assembly.queue.state)['mode'] not in ('waiting-for-verified-inputs','waiting-for-current-worker')
            or (R/'unity/VideoEditing/Temp/UnityLockfile').exists() or g.busy_reason()):
        return False
    program = 'edit103_terms.py'
    store(START,dict(driver=key,method=pins[program],prior=sha(prior),at=time.time(),study=STUDY))
    proc = subprocess.Popen([sys.executable,'-B','-u','-X','utf8',P/program,'preview'],
                            cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        worker.update(child=g.identity(proc.pid))
    finally:
        code = proc.wait()
    worker.update(child=None)
    if code:
        raise RuntimeError(('Inspect 103 teaching preview',code))
    diff, = (assembly.ROOT/'terms').glob('edition-*/label-diff.json')
    report = read(diff)
    assert report['prior']==sha(prior) and len(report['checks'])==20 and not report['humanApproved']
    assert report['preview']==sha(diff.parent/'preview.json') and sha(paired103.STUDY)==STUDY
    print(time.ctime(),diff,sha(diff),flush=True)
    return True


def wait(key):
    preflight()
    g = guard()
    ticket = g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while assembly.permitted(g) and sha(Path(__file__))==key:
            if (not assembly.WAIT.exists() and not (W/'voice106-wait.json').exists()
                    and not (W/'paired103-wait.json').exists() and assembly.clear(g)):
                worker = g.SingleWorker(path=ACTIVE)
                worker.acquire()
                try:
                    if start(g,worker,key) is not False:
                        return
                finally:
                    worker.close()
            time.sleep(23)
    finally:
        ticket.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        print('Sources',len(preflight()),'assembly pending',assembly.WAIT.exists(),sha(Path(__file__)))
    elif len(sys.argv)==3 and sys.argv[1]=='--once' and sys.argv[2]==sha(Path(__file__)):
        wait(sys.argv[2])
    else:
        raise SystemExit('Pass no arguments to check, or --once and the program SHA-256')
