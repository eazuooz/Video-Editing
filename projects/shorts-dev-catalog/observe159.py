"""Review the four independent gameplay leads for 159–162 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
import time
import pilots133 as driver
from series import guard
from series import O, P, W, read, sha


STUDIES = {
    159: '89eb7f3b8e6ae6149f9b2637cc2628cd2fdee2fcb644943ef1187023c6fe1548',
    160: '947944fce6205c9d12b0a3ffa41894988bf2b628a4e811de5c5f89f0562b8d9a',
    161: '5e145b233186a437158f2efaa28e32bebc8d88da8fd4b5e3cfefa2b7e01966e1',
    162: 'a6490ea2d9865d8fbca9cd7abbbe506f2404bd79c8ba1a484d22de68cd13ce95',
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133','observe139','pivot119','localview',
         'observe143','pilots143','pilots139','recheck119','observe147','pilots147','reboard100',
         'recover-lab','observe151','pilots151')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe159-wait.json'
    watch.WORKER = W/'observe159-worker.json'


SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS = {
    159: ('edge159', '6bce61b437f90210', 204),
    160: ('line160', '3ff84f13b9058927', 564),
    161: ('shelf161', 'b5a249c34bea00f2', 201),
    162: ('return162', '796ccd2a6e2faf92', 397),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots159-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots159-wait.json')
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
