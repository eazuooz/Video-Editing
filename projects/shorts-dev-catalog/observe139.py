"""Review the four independent gameplay leads for 139–142 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
from series import O, P, W, read, sha


STUDIES = {
    139:'fd3a9251b0da968c9ecf359585e40bac7a7eda4c23be515f66e33499e716ed82',
    140:'9399322886402f804997b16539c8e2238b6d19c9d580957ca112a702d0132c32',
    141:'bea08f24a785e00a9ce5aac6186008fa86fd8473c7dde6952566ea238ee4be78',
    142:'ffb28dbbd8bb25096a1ac547a2ed7e58385c0b01c1406e7dd2ce871245a2c2df'
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe139-wait.json'
    watch.WORKER = W/'observe139-worker.json'


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Verification required')
    configure()
    key = sha(watch.DRIVER)
    queue = watch.assembly.queue
    pending = queue.scope_check(read(O/'status.json'))
    for n in STUDIES:
        assert n in pending and not queue.sibling_exists(n)
        print(n, watch.candidate(n)[0]['id'], watch.fresh(n), flush=True)
    if not sys.argv[1:]:
        print(key)
    elif sys.argv[1:]==['--once',key]:
        watch.run(key)
    else:
        raise SystemExit('Read-only inventory, or --once followed by the driver hash')
