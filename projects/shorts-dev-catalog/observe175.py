"""Review the four independent gameplay leads for 175–178 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
import time
import pilots133 as driver
from series import guard
from series import O, P, W, read, sha


STUDIES = {
    175: '0e8a6acd3df745401c8fca4c2a72bc19c6220a856f171cc822935b6450c140c9',
    176: 'd0e2cfd90ca9a2981443e19568a8dede01deb7950af8f954a07a54e26293f4e5',
    177: 'c0ca7adfba5f863f54ea382037f6861dc722d5a0ba8a66de2fe2b99b0ae0ea0a',
    178: '475b539f5ffaa2be37fe0586d38523a0b7a8ba4c8b2354d51be6105292ecb41a',
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133','observe139','pivot119','localview',
         'observe143','pilots143','pilots139','recheck119','observe147','pilots147','reboard100',
         'recover-lab','observe151','pilots151','observe159','pilots159','observe163','pilots163','observe167','pilots167','observe171','pilots171')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe175-wait.json'
    watch.WORKER = W/'observe175-worker.json'


SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS = {
    175: ('seat175', '6344d31f3ec58c6d', 230),
    176: ('shard176', '7a9fc1c9788dec37', 438),
    177: ('pet177', '2bc72aa8e7b80ee6', 378),
    178: ('porter178', '35a5d91f3009d851', 393),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots175-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots175-wait.json')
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
