"""Review the eight independent gameplay leads for 151–158 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
import time
import pilots133 as driver
from series import guard
from series import O, P, W, read, sha


STUDIES = {
    151: '3680e7524b84181750d8503683953ee257d17252c6f7a565761565586a43b5d2',
    152: 'e908616f58dffd32fe02a27d39ba0b4b7744252d10f791e861c8fe69fcf2bdff',
    153: '51e9b2fcdccaf2291531b2ddedb3697a88d575b7ae8cf9b4e23df53370e9a92f',
    154: '9fa1aa3ab8d50580dd945ee7f7d5dd329e7c3d729217c715794e9a7e73b25efd',
    155: '98eda91cfd92273601ab934e78202b22ca632272eace7d28241b68d78fc94299',
    156: '591045c0e91f46af4427df0a96243d3ee8392d1f8d37df3913c0f89fb3075122',
    157: '73605f880e127f8b48057ec84752d254253b61326529a0a55041a52de1ad027d',
    158: '1566db6d45086f652c20c9d96990f35b5ed209011b4a37eacc8b55aabcf0bd86',
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133','observe139','pivot119','localview',
         'observe143','pilots143','pilots139','recheck119','observe147','pilots147','reboard100')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe151-wait.json'
    watch.WORKER = W/'observe151-worker.json'


SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS = {
    151: ('tempo151', '9fb681fcf7e6b3a2', 227),
    152: ('dock152', 'd70305261b2a0ee1', 229),
    153: ('cover153', 'f5783c6586246c08', 220),
    154: ('lens154', '1dff68f2652ed300', 210),
    155: ('harbor155', 'f2c22dbc6e8b413b', 210),
    156: ('rope156', '448177cea58a2600', 364),
    157: ('tank157', '0ae8550746a8bc66', 173),
    158: ('rack158', '4553260fa443c93f', 206),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots151-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots151-wait.json')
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
