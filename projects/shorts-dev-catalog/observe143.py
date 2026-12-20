"""Review the four independent gameplay leads for 143–146 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
import time
import pilots133 as driver
from series import guard
from series import O, P, W, read, sha


STUDIES = {
    143:'23ffc6b4f0e3d7f24f436823b7fb54b0e0114a51e7211310517994b6e7d96201',
    144:'924a4c98e97725f69b34fcb37f0e64f9d81440bc7a6134f43e665e6c648109ec',
    145:'9ee991c4bc64727d8499b8d04e4dfe9690024476e068e22798d020be66f466ff',
    146:'594c9a167c68413a7c94899a12be5e2e2d5246e1c1897550cbe6d9ed06a48b68'
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133','observe139','pivot119','localview')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe143-wait.json'
    watch.WORKER = W/'observe143-worker.json'


SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS={
    143:('tracing143','5948191162bec0de',194),
    144:('blend144','bb3416ed288d028e',216),
    145:('coat145','51dc2f24e26a712f',218),
    146:('press146','64b3c0bf5433ebce',214),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots143-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots143-wait.json')
    waiter.acquire()
    try:
        for job in jobs:
            n=job['n']
            while driver.prior.allowed(g):
                if sha(Path(__file__))!=key or sha(P/'pilots133.py')!=SOURCE:
                    raise ValueError('Source changed')
                if driver.prior.started(job):
                    break
                if not driver.wait.exists() and not (W/'pilots139-wait.json').exists() and driver.ready(g):
                    try:
                        if driver.launch(g,job):
                            break
                    except (ValueError,AssertionError,RuntimeError) as error:
                        if not driver.prior.launch_file(job).exists():
                            raise
                        print('Inspect retained pilot',n,type(error).__name__,flush=True)
                        break
                time.sleep(18)
            else:
                return
    finally:
        waiter.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    configure()
    jobs=prepare()
    for n in SHOTS:
        print(n, watch.candidate(n)[0]['id'], watch.fresh(n), flush=True)
    if sys.argv[1:]==['--once',key]:
        watch.run(key)
        if driver.prior.allowed(guard()) and sha(Path(__file__))==key:
            follow(key,jobs)
    elif not sys.argv[1:]:
        print(key)
        for job in jobs:
            print(job['key'],job['count'],driver.prior.started(job))
    else:
        raise SystemExit('No arguments to review, or --once with the source hash')
