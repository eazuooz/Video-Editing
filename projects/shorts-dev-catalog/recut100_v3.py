"""Run the revised picture check once after the original assembly has been preserved."""
import sys
import time
from pathlib import Path
import assembly100 as original
from series import W, Q, O, P, R, read, sha, store, guard

WAIT = W/'recut100-load-wait.json'
ACTIVE = W/'recut100-load-worker.json'
SOURCES = P/'trials/100-recut-v3.json'
LAUNCH = Q/'100/recut-v3-launch.json'
EVIDENCE = P/'trials/100-assembly-source-v3.json'


def previous_files():
    previous = read(P/'trials/100-assembly-source-v2.json')
    root = original.ROOT
    grid = root/previous['grid']['path']
    preview = grid.parent/'preview.json'
    assert sha(preview)=='515c48121fb538ed84c2ac734bb4743d97891110fb5a56b7e46a4cbd5e9cafbb'
    assert sha(grid)==previous['grid']['sha256']==read(preview)['grid']
    assert sha(grid.parent/'inputs.json')==read(preview)['inputs']
    files = [original.result(0), original.result(1), grid, grid.parent/'levels.json', preview]
    assert [sha(files[k]) for k in (0,1,3)]==[read(root/'recut-v2-launch.json')['prior'][k] for k in (0,1,3)]
    return files


def inputs():
    original.check_scope()
    record = read(SOURCES)
    assert record['n']==100 and not record['published']
    assert record['before']==sha(P/'trials/100-assembly-source-v2.json')
    assert record['review']==sha(original.ROOT/'edition-e63782d2351b07843a0c/inspection.json')
    assert all(sha(P/name)==digest for name,digest in record['programs'].items())
    assert {p.name for p in original.ROOT.glob('edition-*')}=={'edition-19ffeee10fab0f8c7d9c','edition-e63782d2351b07843a0c'}
    assert not EVIDENCE.exists() and not LAUNCH.exists()
    previous_files()
    return sha(SOURCES)


def permitted(g):
    return original.permitted(g) and not original.WAIT.exists() and not original.ACTIVE.exists()


def clear(g):
    return (permitted(g) and not g.LEASE.exists()
            and not any(p!=ACTIVE for p in W.glob('*worker.json'))
            and not any(p!=original.queue.session for p in W.glob('*-session.json'))
            and read(original.queue.state)['mode'] in ('waiting-for-verified-inputs','waiting-for-current-worker')
            and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists() and not g.busy_reason())


def once():
    fingerprint=inputs()
    g=guard()
    task=g.SingleWorker(path=WAIT)
    task.acquire()
    try:
        while original.permitted(g):
            if not permitted(g) or not original.studies.idle(g):
                time.sleep(11)
                continue
            worker=g.SingleWorker(path=ACTIVE)
            worker.acquire()
            try:
                if not clear(g):continue
                assert inputs()==fingerprint
                outcomes=previous_files()
                if not all(outcomes):raise RuntimeError('Original assembly still incomplete')
                from review100_v3 import inspect, reserve
                with reserve('review-100-load-v3'):
                    assert inputs()==fingerprint and permitted(g)
                    store(LAUNCH,dict(at=time.time(),source=fingerprint,prior=[sha(p) for p in outcomes]))
                    print(time.ctime(),'Inspect corrected shots',flush=True)
                    inspect()
                    grid=read(EVIDENCE)['grid']
                    qa=(original.ROOT/grid['path']).parent
                    preview=read(qa/'preview.json')
                    assert preview['grid']==grid['sha256']==sha(qa/'inspection.json')
                    assert len(preview['images'])==140 and preview['patch']==sha(qa/'patch.json')
                    print(time.ctime(),qa.name,sha(qa/'preview.json'),flush=True)
                    return
            finally:
                worker.close()
    finally:
        task.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:once()
    elif not sys.argv[1:]:print(inputs())
    else:raise ValueError('Use --once or omit for read-only checks')
