"""Review the four independent gameplay leads for 147–150 with the catalog sampler."""
from pathlib import Path
import sys

import watch130 as watch
import frame119_v2 as wider
from series import Q
import time
import pilots133 as driver
from series import guard
from series import O, P, W, read, sha


STUDIES = {
    147:'3cb276b0500e0bf26ceadb8f5e8e4b94fbccb8bde2629089985dc31d62fa78a3',
    148:'5304e31a622341da3dbed7aef756be231a7a5d82098b9b4561abdc95ec52766b',
    149:'79fb43b31bd648b1d93c3b285c119a0d8757ca44c1ba16d6a0bf8fa00fa46593',
    150:'392c4ca7d5fa2088b0049b0a6677e6ab997ca16f63ec803196ebcdadce43f300'
}
PRIOR = ('deliver100','staged100','teaching103','watch130','observe133','observe133-media',
         'observe135','observe135-media','pilots133','observe139','pivot119','localview','observe143','pilots143','pilots139')


def configure():
    source = '367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert __debug__ and sha(P/'watch130.py') == source and set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = STUDIES.copy()
    watch.PRIORITY += PRIOR
    watch.DRIVER = Path(__file__)
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':source})
    watch.WAIT = W/'observe147-wait.json'
    watch.WORKER = W/'observe147-worker.json'


SOURCE='1884f99a894ddbb7f1861e26697c6ea2a62ed1a936627e376ff70641c9edb32c'
SHOTS={
    147:('duel147','3fcdb60b30a15a97',175),
    148:('plaza148','af601672827d45ed',216),
    149:('card149','2fb30e710a43570e',204),
    150:('raft150','6123e68bd1e0d292',327),
}


def prepare():
    if not __debug__ or sha(P/'pilots133.py')!=SOURCE or set(driver.SHOTS)!=set((117,118,*range(133,139))):
        raise ValueError('Check previous pilot module')
    # This Python process has its own copy of the imported settings.
    driver.SHOTS=SHOTS.copy()
    driver.active=W/'pilots147-worker.json'
    return [driver.prepare(n,key) for n,(_,key,_) in SHOTS.items()]


def extended_source():
    assert __debug__ and sha(P/'frame119_v2.py')=='50bfce775c718aec5055770a511385a2363ba4345696002339712c9f839333aa'
    identity,items=wider.prepare(119)
    assert set(items)=={'G1','G2'}
    return wider.output(identity)


def inspect_119(key):
    """The first two samples stop during the motion. Keep the earlier comparison intact."""
    g=guard()
    path=extended_source()
    marker=Q/'119'/('inspect-'+path.parent.name+'.json')
    wait=g.SingleWorker(path=W/'recheck119-wait.json')
    wait.acquire()
    try:
        while driver.prior.allowed(g) and sha(Path(__file__))==key:
            if marker.exists() or path.parent.exists():
                print('Review retained evidence first',path,flush=True)
                return
            if any((W/(s+'-wait.json')).exists() for s in watch.PRIORITY) or not driver.ready(g):
                time.sleep(21)
                continue
            active=W/'recheck119-worker.json'
            ticket=g.SingleWorker(path=active)
            ticket.acquire()
            try:
                if any(p!=active for p in W.glob('*worker.json')) or g.busy_reason():
                    time.sleep(3)
                    continue
                if not driver.prior.allowed(g) or sha(Path(__file__))!=key:
                    return
                assert path==extended_source()
                with marker.open('x',encoding='utf8') as f:
                    import json
                    json.dump(dict(script=key,at=time.time(),review=str(path)),f)
                wider.run(119,True)
                print(119,path,sha(path),flush=True)
                return
            finally:
                ticket.close()
    finally:
        wait.close()


def follow(key,jobs):
    g=guard()
    waiter=g.SingleWorker(path=W/'pilots147-wait.json')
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
    print(extended_source(),flush=True)
    for n in SHOTS:
        print(n, watch.candidate(n)[0]['id'], watch.fresh(n), flush=True)
    if sys.argv[1:]==['--once',key]:
        try:
            inspect_119(key)
        except (AssertionError,ValueError,RuntimeError,OSError) as err:
            print('Inspect 119 extended study',type(err).__name__,flush=True)
        watch.run(key)
        if driver.prior.allowed(guard()) and sha(Path(__file__))==key:
            follow(key,jobs)
    elif not sys.argv[1:]:
        print(key)
        for job in jobs:
            print(job['key'],job['count'],driver.prior.started(job))
    else:
        raise SystemExit('No arguments to review, or --once with the source hash')
