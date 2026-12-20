"""Review the four independent gameplay leads for 199–202 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
import time
import pilots133 as driver
from series import guard
from series import O, P, W, read, sha


STUDIES = {
    199: '9cc0e411bfa25958992b43394ea09a0f035853fd544bef77d7bd481dd1ed41dc',
    200: 'a6d1c1cca067804d1ee5a914df45b26bd761fe27e2bfe123fa001bf87bfc1c9c',
    201: 'b20005b1591dba5a9c0811674fe50c0420f9943d0a3db7df9a5840a62a8ebce0',
    202: '62e8b693bd774fc26e0df6732cbc78dfc9c583a639f01854ec7d580c8c26b3b2',
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133','observe139','pivot119','localview',
         'observe143','pilots143','pilots139','recheck119','observe147','pilots147','reboard100',
         'recover-lab','observe151','pilots151','observe159','pilots159','observe163','pilots163','observe167','pilots167','observe171','pilots171','observe175','pilots175','observe179','pilots179','observe183','pilots183','observe187','pilots187','observe191','pilots191','observe195','pilots195')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe199-wait.json'
    watch.WORKER = W/'observe199-worker.json'


SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS = {
    199: ('lap199', '394b416d3593c116', 345),
    200: ('card200', '26db0cce21e1f583', 230),
    201: ('aisle201', 'f7d24e5fdbad686a', 499),
    202: ('paw202', 'c77ccadf85ab0bc1', 376),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots199-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots199-wait.json')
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
