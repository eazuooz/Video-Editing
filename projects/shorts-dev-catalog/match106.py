"""Use the first monitor only if it reproduces the samples actually heard."""
import sys
import time

import pickup106 as pickup
from series import P,Q,W,guard,sha,read

AUDITION=P/'trials/106-take-audition-v1.json'
SHA='c830070d6454e5ab79e023c4e0ef1279961b510898717437a639adff979d1660'
WAIT=W/'listen106-wait.json'


def compare(spec,monitor,data):
    heard=spec['playback']
    if (monitor['voice']!=spec['voice'] or monitor['plan']!=spec['plan']
            or monitor['betweenTakes']!=heard['betweenTakes'] or monitor['starts']!=spec['listen']
            or pickup.raw.digest(data)!=heard['pcm'] or len(data)!=2*heard['samples']
            or [pickup.raw.digest(data[j:j+480000]) for j in range(0,len(data),480000)]!=heard['slices']):
        raise ValueError('Listen to the changed audio before editing')


def prepare():
    if not __debug__ or sha(AUDITION)!=SHA:
        raise ValueError('Review original audition')
    spec=read(AUDITION)
    assert sha(P/'pickup106.py')==spec['driver'] and sha(P/'test_pickup106.py')==spec['test']
    pickup.first.scope()
    assert sha(pickup.first.PLAN)==spec['plan']==pickup.PLAN and not pickup.START.exists()
    meta=Q/'106'/('monitor-'+spec['voice'][:20])/'inputs.json'
    if not meta.exists():
        return None
    pin=sha(meta)
    monitor=read(meta)
    heard=spec['playback']
    data=pickup.raw.pcm(meta.parent/'line-monitor.wav',monitor['monitor'],heard['samples'])
    compare(spec,monitor,data)
    return dict(spec,audition=SHA,monitor=pin,rawMonitor=monitor['monitor'],
                listeningCopies=dict(record=pin,samples=heard['samples'],slices=heard['slices']))


def run():
    g=guard()
    session=pickup.first.session(g)
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        end=time.monotonic()+pickup.first.MAX_WAIT
        while time.monotonic()<end:
            assert session==pickup.first.session(g) and read(WAIT)==wait.record
            rec=prepare()
            if rec:
                # Wait until the catalog has closed its own worker before any revision.
                if not pickup.first.assembly100.studies.idle(g):
                    time.sleep(12)
                    continue
                if not pickup.LISTEN.exists():
                    pickup.first.create(pickup.LISTEN,rec)
                assert read(pickup.LISTEN)==rec
                return pickup.once(sha(pickup.LISTEN))
            time.sleep(12)
        raise TimeoutError('No matching catalog monitor window')
    finally:
        wait.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        print('Identical catalog copy ready:',prepare() is not None)
    elif sys.argv[1:]==['--once',SHA]:
        run()
    else:
        raise SystemExit('Use --once with the original audition SHA-256')
