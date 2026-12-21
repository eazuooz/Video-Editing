"""Verify a complete native take after the Python parent left, without relaunching Unity."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys

import psutil

import film114 as film
from series import D, Q, R, W, guard, read, sha


KEY='5598f179f54caae1a2ed33dbe0b13ef91b97e9be9cc113aa395448dda5ccb5a8'
NAME='tank114-4ce8f7189b6eb06e'
EXIT='2abdf658c62559b040aef17453294f6fd2f59306abb4fb5ce92cbb49f9a33076'
PINS={
    film.WAIT:'5b19934322811692c52586d49df2a7e46c28caaadb559fae86d75a5b17909583',
    film.ACTIVE:'72d1950f9d336719b1cb3112409d97f010b706a7752fe063f3b0ccf02ad7b165',
    W/'worker.json':'b3f99aa242270c331cf84baf2e33412e7b0f771fd0e593f4ebfd9c93ba79246a'
}
LEASE='06a298840c00706e42a1ce1a45bc815cdde0e1085173d507021995dd5ed6f2b3'
check=film.require


def verify_capture():
    k,meta,settings,data=film.checked(KEY)
    folder=W/NAME
    attempt=film.ROOT/(NAME+'-attempt.json')
    finish=film.ROOT/(NAME+'-observed-exit.json')
    check(sha(finish)==EXIT and NAME=='tank114-'+k and read(attempt)==meta,'Changed inputs')
    exit=read(finish)
    check(exit['rc']==0 and exit['activeWorker']==PINS[film.ACTIVE]
          and all(exit[p] for p in ('checkedEntry','checkedEnginePath','checkedProject','checkedLogPath')),
          'Cannot certify the child')
    check(folder.with_suffix('.txt').read_bytes()==settings and folder.with_suffix('.jsonl').read_bytes()==data,
          'Mismatched camera instructions')
    check((folder/'done.txt').read_text('utf-8-sig').strip()==f"{meta['inputs']['engine']['version']} {meta['count']}",
          'Incomplete capture')
    frames=sorted(folder.glob('*.png'))
    check([p.name for p in frames]==[f'{i:05}.png' for i in range(1521)],'Missing poses')
    pairs=film.tank.lines(folder/'trace.jsonl')
    film.pilot.pilot.checks114.compare_paths(film.tank.lines(folder/'paths.jsonl'))
    _,flags=film.pilot.pilot.inspect_trace([json.loads(s) for s in data.splitlines()],pairs)
    check(len(pairs)==3042,'Missing view')
    logs={name:sha(folder/name)for name in ('done.txt','paths.jsonl','trace.jsonl','shell.txt')}
    return dict(inputs=sha(attempt),logs=logs,traceCount=len(pairs),flags=flags,
                frames={p.name:sha(p)for p in frames},visualReview=False,humanApproved=False,accepted=False,
                recoveredAfterParentExit=True,observedExit=EXIT,receiptSource=sha(Path(__file__)))


def ensure_idle(g):
    check(sha(g.LEASE)==LEASE and not (R/film.tank.unity/'Temp/UnityLockfile').exists(),'Reservation changed')
    rec=read(g.LEASE)
    check(g.ours(rec) and rec['phase']=='tank114-camera' and Path(rec['output'])==D and not g.alive(rec),
          'Owner not resolved')
    check(not any(psutil.pid_exists(pid) for pid in [74916,85744,81264]),'Recheck process identity')
    check(not any(p.ppid() in (74916,85744,81264) for p in psutil.process_iter()),'Check remaining children')
    check(not g.busy_reason(own_token=rec['token']),'Check current GPU users')
    return rec


def reconcile(write):
    g=guard()
    rec=ensure_idle(g)
    for path,h in PINS.items():
        check(sha(path)==h,'Marker changed')
        old=read(path)
        check(g.ours(old) and old['pid']==rec['pid']==74916 and old['createTime']==rec['createTime']
              and not g.alive(old) and not g.alive(old['child']),'Check owner and child')
    check(set(W.glob('*worker.json'))=={film.ACTIVE,W/'worker.json'},'Concurrent work')
    result=verify_capture()
    print('Verified',len(result['frames']),result['traceCount'],len(result['flags']))
    if not write:
        return
    ensure_idle(g)
    proof=film.ROOT/(NAME+'-native.json')
    film.tank.record(proof,result)
    # Existing singleton API archives these exact inactive markers and preserves live children.
    with ExitStack() as stack:
        for path,h in PINS.items():
            check(sha(path)==h,'Changed marker')
            ticket=g.SingleWorker(path=path)
            ticket.acquire()
            stack.callback(ticket.close)
        check(ensure_idle(g)==rec and sha(g.LEASE)==LEASE,'Changed reservation')
        archived=g.archive(g.LEASE,rec['token'])
        check(sha(archived)==LEASE,'Check archived lease')
    print('Verified receipt and archived only the completed reservation',sha(proof))


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--archive-ended',KEY]):
        raise SystemExit('Use no arguments to inspect or --archive-ended and the signed camera input')
    reconcile(bool(sys.argv[1:]))
