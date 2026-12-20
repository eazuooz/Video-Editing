"""Queue just the checked shots 139–142. Reuse the existing launch, lease and probe path."""
from pathlib import Path
import sys
import time
import pilots133 as driver
from series import W, P, guard, sha

SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS={
    139:('station139','3150832421c2fcfd',196),
    140:('climb140','d9facdd7f80587c6',209),
    141:('lens141','7c326760749785c3',216),
    142:('masks142','b8c500403f069150',193),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots139-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots139-wait.json')
    waiter.acquire()
    try:
        for job in jobs:
            n=job['n']
            while driver.prior.allowed(g):
                if sha(Path(__file__))!=key or sha(P/'pilots133.py')!=SOURCE:
                    raise ValueError('Source changed')
                if driver.prior.started(job):
                    break
                if not driver.wait.exists() and driver.ready(g):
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
    jobs=prepare()
    if sys.argv[1:]==['--once',key]:
        follow(key,jobs)
    elif not sys.argv[1:]:
        print(key)
        for job in jobs:
            print(job['key'],job['count'],driver.prior.started(job))
    else:
        raise SystemExit('No arguments to review, or --once with the source hash')
