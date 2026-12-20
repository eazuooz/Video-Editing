"""Review the four independent gameplay leads for 179–182 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
import time
import pilots133 as driver
from series import guard
from series import O, P, W, read, sha


STUDIES = {
    179: '813d1357dbada93766adda35f449b6b98a0dbad3388580d607b6cdf35bd977af',
    180: 'b6e7ae91e15560bef36e8ff5f525a1c88844ac2daeaf135536d24e9ff64d5bfb',
    181: '75cf9126a186f7df3d7edad9877abe45ad58cf35c50b377fbe4415c3d08e9869',
    182: '36564ce1b37d2c371701a79f86d810d7d9dd68236c17db18649330694efa20d9',
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133','observe139','pivot119','localview',
         'observe143','pilots143','pilots139','recheck119','observe147','pilots147','reboard100',
         'recover-lab','observe151','pilots151','observe159','pilots159','observe163','pilots163','observe167','pilots167','observe171','pilots171','observe175','pilots175')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe179-wait.json'
    watch.WORKER = W/'observe179-worker.json'


SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS = {
    179: ('net179', '4826a4cf56b32e63', 230),
    180: ('gloss180', '7d00dae039dd766b', 552),
    181: ('turn181', 'f9e6fa8faeb2cbe0', 305),
    182: ('rain182', '1244deff21472038', 309),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots179-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots179-wait.json')
    waiter.acquire()
    try:
        for job in jobs:
            n=job['n']
            while driver.prior.allowed(g):
                if sha(Path(__file__))!=key or sha(P/'pilots133.py')!=SOURCE:
                    raise ValueError('Source changed')
                if driver.prior.started(job):
                    break
                if not driver.wait.exists() and not any((W/(keyname+'-wait.json')).exists() for keyname in PRIOR) and driver.ready(g):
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
