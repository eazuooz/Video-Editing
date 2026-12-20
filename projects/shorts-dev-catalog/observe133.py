"""One-shot follow-up to watch130. Only the close-up study and two new muted sources."""
from pathlib import Path
import sys
import time

import focus114
import watch130 as watch
from series import O, P, W, guard, read, sha


RUNNER = Path(__file__)
FOCUS = '9664266fc4ba652d5af520fefa5f712fdb6b9fd6b2507af4f3b9a02b56497da4'
STUDIES = {
    133: '92d2b39173c71c27f2df03e1b7dbc6fea70484f3a557a57ba4d3d644174a79f9',
    134: '89d1b2a84a9609a175243c8a066c72455c41f3283d87b2434caa8db3c0e77bca',
}
WAIT = W/'observe133-wait.json'
PRIOR = ('checkcolour100','assembly103','teaching103','voice106','watch130','board115')


def sources():
    assert sha(P/'watch130.py')=='367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert sha(P/'focus114.py')=='d2a6b65dad62dd24551c60fec8bfb5bc638aa72b4128f9001bd83d1bfdb09d02'
    assert all(sha(P/f'trials/{n}-reference-study.json')==s for n,s in STUDIES.items())
    assert focus114.prepare()[0]==FOCUS
    queue = watch.assembly.queue
    assert 114 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(114)
    return sha(RUNNER)


def isolated_config():
    # watch130 is imported only in this process. Preserve its three studies,
    # exact source metadata checks, media inventory and one-attempt markers.
    assert set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY = tuple(dict.fromkeys(watch.PRIORITY+PRIOR))
    watch.DRIVER = RUNNER
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':sha(P/'watch130.py')})
    watch.WAIT = W/'observe133-media-wait.json'
    watch.WORKER = W/'observe133-media-worker.json'


def once(key):
    g = guard()
    ticket = g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while watch.assembly.permitted(g) and sha(RUNNER)==key:
            if any((W/(p+'-wait.json')).exists() for p in PRIOR) or not watch.assembly.studies.idle(g):
                time.sleep(20)
                continue
            assert sources()==key
            if not focus114.destination(FOCUS).exists():
                try:
                    path = focus114.extract(FOCUS)
                    print(114,sha(path),flush=True)
                except (ValueError,RuntimeError,OSError,AssertionError) as error:
                    print('Inspect focus114',type(error).__name__,flush=True)
            if watch.assembly.permitted(g) and sources()==key:
                watch.run(key)
            return
    finally:
        ticket.close()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Verification required')
    key = sources()
    isolated_config()
    if not sys.argv[1:]:
        print(key,'114 exists',focus114.destination(FOCUS).exists())
        for n in STUDIES:
            print(n,watch.candidate(n)[0]['id'],watch.fresh(n))
    elif sys.argv[1:]==['--once',key]:
        once(key)
    else:
        raise SystemExit('Expected no arguments or --once with the exact source hash')
