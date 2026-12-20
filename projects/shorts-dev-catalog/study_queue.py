"""Finite follow-on work for the open catalog. No retries or publication."""
from pathlib import Path
import sys
import subprocess
import time

from series import W, P, Q, O, R, D, disk, sha, read, store, guard
import run_remaining as queue
import queued_pilots as earlier


JOBS = {
    103: ('guide103.py', '--sheet', '38461cfbee2cad06e7928354d5a4637a2289f6b36a4e58b76d95a19bd291aae9',
          'guide-7056a66638461cfbee2c/overview.json'),
    110: ('select110.py', '--extract', 'ccac53581f35edb76917dcc832717e8b2c3f08907e8fb3c775a3453c62b4983e',
          'contact-ccac53581f35edb7/frames.json'),
    111: ('pilot111.py', 'pilot', '004c03cd24bf3ccbde998a45e4ed7594d193b44e69cb3986258a41f391bf1142',
          'concertina111-874a03b0d29dc443-check.json'),
    112: ('pilot112.py', 'pilot', '96698be0dce7189d1d0b6e100299d919b9069986699565c854e6594e1147ffb1',
          'mine112-84b62ccaa7326926-check.json'),
    118: ('acquire118.py', '--acquire', '27084f40b78218470007d63df59649a17ada5c04cfa39c57bca31ce8188d01fd',
          'XYCm3En92_E/evidence.json'),
}
WAIT = W/'catalog-studies-wait.json'
ACTIVE = W/'catalog-studies-worker.json'


def paths(n):
    script, arg, fingerprint, name = JOBS[n]
    folder = Q/str(n)
    output = (D/'game' if n == 118 else folder)/name
    launch = folder/('study-'+fingerprint[:16]+'-launch.json')
    return P/script, arg, fingerprint, output, launch


def started(n):
    _, _, _, output, launch = paths(n)
    if output.exists() or launch.exists():
        return True
    if n in (111, 112):
        prefix = output.name.removesuffix('-check.json')
        return any(W.glob(prefix+'*')) or any(output.parent.glob(prefix+'*'))
    return output.parent.exists() and any(output.parent.iterdir())


def verify(n):
    script, arg, pin, output, launch = paths(n)
    if not __debug__ or sha(script) != pin:
        raise ValueError('Program changed')
    assert sha(P/'queued_pilots.py') == '2af8c4c7a4c3eb7dc9d1f0296f212bbea70c41eb523525df12cd6299ccf47d75'
    assert all(sha(P/k) == v for k, v in read(P/'trials/remaining98-programs.json').items())
    disk()
    if (n not in queue.scope_check(read(O/'status.json')) or queue.sibling_exists(n)
            or (P/f'delivery/{n}.json').exists() or (O/str(n)/'captioned.mp4').exists()
            or (P/f'plans/{n}.json').exists()):
        raise ValueError('Target changed')
    if n in (111, 112):
        pilot = __import__(script.stem)
        key, cfg, _, _ = pilot.prepare()
        assert key in output.name and cfg['count'] == {111:140, 112:129}[n]
    if n == 118:
        import acquire118
        assert output.parent.name == acquire118.current()['id']
    if n == 110:
        import select110
        assert list(select110.prepare()) == ['G1', 'G2']
    if n == 103:
        import guide103
        assert len(guide103.checked_pilot()) == 193
        assert output.parent.name == 'guide-'+guide103.CHECK_SHA[:8]+pin[:12]
    return script, arg, pin, output, launch


def inspect(n, result):
    record = read(result)
    if n in (111,112):
        assert len(record['frames']) == {111:140,112:129}[n] and not record['flags']
        assert not record['visualReview'] and not record['humanApproved']
    elif n == 103:
        assert record['sheet'] == sha(result.with_suffix('.png')) and not record['humanApproved']
    elif n == 110:
        assert record['decoded'] and not record['sourceAudio'] and set(record['shots']) == {'G1','G2'}
    else:
        assert sha(result.parent/record['name']) == record['sha256'] and not record['publicUseConfirmed']


def idle(g):
    return not earlier.WAIT.exists() and not g.LEASE.exists() and earlier.idle(g)


def run_job(n, g):
    worker = g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        program, arg, pin, output, launch = verify(n)
        if started(n) or queue.stop.exists():
            return
        assert read(queue.state)['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
        store(launch, dict(n=n, method=sha(Path(__file__)), script=pin, time=time.time(), output=output.name))
        proc = subprocess.Popen([sys.executable, '-B','-u','-X','utf8',program,arg],
                               cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(proc.pid), episode=n)
        finally:
            rc=proc.wait()
        worker.update(child=None)
        if rc:
            raise RuntimeError('Review exit code '+str(rc))
        inspect(n, output)
        print('Result', n, sha(output), flush=True)
    finally:
        worker.close()


def run():
    g=guard()
    listener=g.SingleWorker(path=WAIT)
    listener.acquire()
    try:
        for n in JOBS:
            while not queue.stop.exists():
                if not queue.session.exists() or not g.alive(read(queue.session)):
                    return
                if started(n) or idle(g):
                    break
                time.sleep(15)
            if queue.stop.exists():
                return
            if started(n):
                continue
            try:
                run_job(n,g)
            except (AssertionError,RuntimeError,ValueError,OSError) as e:
                print('Inspect',n,type(e).__name__,flush=True)
    finally:
        listener.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:
        run()
    elif not sys.argv[1:]:
        for n in JOBS:
            print(n,verify(n)[3].name,started(n))
    else:
        raise ValueError('Expected --once or no arguments')
