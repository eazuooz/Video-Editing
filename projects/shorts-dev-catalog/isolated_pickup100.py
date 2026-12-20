"""Resume the reviewed edit in a separate TTS process so its CUDA allocation dies before the next guard."""
from pathlib import Path
import subprocess
import sys
import time

import run_remaining as queue
import catalog_reuse
import catalog_revise
import narrate
import pickup100
import pickup2_100 as requested
import select106
from series import P, R, Q, W, O, guard, disk, read, sha, store


def validate():
    if not __debug__ or sha(P/'pickup2_100.py') != 'ae09b190b5612fb771451513b27de8289a779990667d1da6eea8fc8a3228d891':
        raise ValueError('Check revised voice instructions')
    return requested.pending()


def eligible(spec, g):
    key = spec['voice'][:20]
    audit = Q/'100'/('blind-'+key)/'audit.json'
    monitor = Q/'100'/('monitor-'+key)/'inputs.json'
    state = read(queue.state)
    if any(item['status']=='inspect' and item['job'][3]==spec['voice'] for item in state['attempts']):
        raise RuntimeError('Check earlier readback')
    return (audit.is_file() and monitor.is_file() and state['mode']=='waiting-for-verified-inputs'
            and not list(W.glob('*worker.json')) and not g.LEASE.exists() and not g.busy_reason())


def execute():
    spec = validate()
    g = guard()
    wait = g.SingleWorker(path=W/'pickup2-100-wait.json')
    wait.acquire()
    try:
        while not queue.stop.exists():
            if not queue.session.exists() or not g.alive(read(queue.session)):
                return
            if eligible(spec, g):
                break
            time.sleep(15)
        else:
            return
        active = g.SingleWorker(path=W/'pickup2-100-worker.json')
        active.acquire()
        try:
            disk()
            assert spec == validate()
            assert read(queue.state)['mode'] in ('waiting-for-verified-inputs', 'waiting-for-current-worker')
            record = pickup100.evidence(spec)
            record.update(firstListening=sha(pickup100.LISTEN), secondListening=sha(requested.LISTEN))
            audit = Q/'100'/('blind-'+spec['voice'][:20])/'audit.json'
            assert not any((item['overlapsOrInvalid'] or item['clip']) and item['id'] not in requested.CHANGES
                           for item in read(audit)['items'])
            if queue.stop.exists():
                return
            store(requested.EDIT, record)
            catalog_revise.revise(100, record)
            if queue.stop.exists():
                return
            plan = sha(P/'plans/100.json')
            assert not narrate.proofpath(100, plan).exists()
            assert sha(P/'narrate.py') == read(P/'trials/remaining98-programs.json')['narrate.py']
            proc = subprocess.Popen([sys.executable, '-B', '-u', '-X', 'utf8', str(P/'narrate.py'), '100'],
                                    cwd=R, creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                active.update(child=g.identity(proc.pid), episode=100)
            finally:
                rc = proc.wait()
            active.update(child=None)
            if rc:
                raise RuntimeError('Inspect narration before continuing')
            assert not (W/'worker.json').exists() and not g.psutil.pid_exists(proc.pid)
            assert plan == sha(P/'plans/100.json') and len(narrate.verify(100, plan)['items']) == 70
            catalog_reuse.carry(100)
            v = sha(narrate.proofpath(100, plan))
            reuse = read(Q/'100'/('blind-'+v[:20])/'reuse.json')
            assert reuse['newIds'] == requested.CHANGES and len(reuse['unchanged']) == 65
            store(Q/'100/pickup2-69e12a15-result.json',
                  dict(plan=plan, voice=v, source=sha(requested.EDIT), unchanged=65, retakes=requested.CHANGES,
                       acceptedRaw=False, humanApproved=False, worker=sha(Path(__file__)), childExited=True))
            if not queue.stop.exists() and 106 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(106):
                select106.run(True)
        finally:
            active.close()
    finally:
        wait.close()


if __name__ == '__main__':
    if sys.argv[1:] == ['--once']:
        execute()
    elif not sys.argv[1:]:
        print(validate()['voice'], requested.CHANGES)
    else:
        raise ValueError('Expected --once or no arguments')
