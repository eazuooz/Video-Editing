"""Sample 135 from the existing source, and check 136–138 with the reviewed media worker."""
from pathlib import Path
import sys
import time

import watch130 as watch
from series import D, O, P, Q, W, guard, read, sha

RUNNER = Path(__file__)
WAIT = W/'observe135-wait.json'
WORKER = W/'observe135-worker.json'
PRIOR = ('checkcolour100','assembly103','teaching103','voice106','watch130','board115',
         'observe133','observe133-media')
EXISTING = '30398a49d2371121af037f9f6399cba8585ba13ddaadc82014980a6a71e1129c'
FRESH = {
    136:'12591cef331696b2e78cbadf36ce5edcbc371c0ab74e25df5715f32e0c23cd68',
    137:'27dc76f1081cb14c64265dd8cd108dfe58438f6fcee9bca95eebef19f902a58c',
    138:'036dd22f55805966d58fc544c2315d6a61f63d2c09e54be85fb211965b5b805c',
}


def previous():
    path = P/'trials/135-reference-study.json'
    assert sha(path)==EXISTING
    study = read(path)
    clip = study['clip']
    reuse = study['existingMedia']
    history = P/'trials/116-138-local-candidates.json'
    assert sha(history)==reuse['record'] and reuse['prior']==61
    assert not study['selected'] and study['localReviewOnly']
    assert reuse['avoid']==read(history)['sources'][clip]['avoidEarlierShotEnvelopes']
    assert all(win['start']>530 for win in reuse['avoid'])
    assert [p.stem for p in (P/'plans').glob('*.json') if clip in p.read_text('utf8')]==['061']
    watch.media.studies.inputs(135)
    assert sha(Q/f'leads/135/{clip}.json')==study['lead']
    assert sha(D/'game'/study['query'])==study['querySha']
    p = D/'game'/clip/'evidence.json'
    assert sha(p)==reuse['evidence']
    info = read(p)
    assert info['id']==clip and info['license']==watch.media.CC
    assert sha(p.parent/info['name'])==info['sha256']==reuse['file']
    return clip, reuse['file']


def configure():
    assert sha(P/'watch130.py')=='367be6d976d8c83d1c6ec6c8f06db78e0e5cefa417db0103a7211ff30df9c319'
    assert set(watch.STUDIES)=={130,131,132}
    watch.STUDIES = FRESH.copy()
    watch.PRIORITY = tuple(dict.fromkeys(watch.PRIORITY+PRIOR))
    watch.DRIVER = RUNNER
    watch.PROGRAMS = dict(watch.PROGRAMS, **{'watch130.py':sha(P/'watch130.py')})
    watch.WAIT = W/'observe135-media-wait.json'
    watch.WORKER = W/'observe135-media-worker.json'


def sample(key,g):
    queue = watch.assembly.queue
    assert 135 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(135)
    clip, digest = previous()
    if not watch.assembly.permitted(g) or sha(RUNNER)!=key:
        return
    root = Q/'135'
    if not any(root.glob('survey-'+clip+'-*')):
        watch.survey.game(135,clip,'10','522','8')
    report, = root.glob('survey-'+clip+'-*.json')
    result = read(report)
    assert result['file']==digest and result['sheet']==sha(report.with_suffix('.jpg'))
    assert [int(t['request']) for t in result['times']]==list(range(10,522,8))
    assert all(10<=t['t']<530 for t in result['times']) and not result['continuous']
    print(135,sha(report),flush=True)


def once(key):
    g = guard()
    waiter = g.SingleWorker(path=WAIT)
    waiter.acquire()
    try:
        while watch.assembly.permitted(g) and sha(RUNNER)==key:
            if any((W/(p+'-wait.json')).exists() for p in PRIOR) or not watch.assembly.studies.idle(g):
                time.sleep(24)
                continue
            worker = g.SingleWorker(path=WORKER)
            worker.acquire()
            try:
                if any(p!=WORKER for p in W.glob('*worker.json')) or g.busy_reason():
                    time.sleep(1)
                    continue
                sample(key,g)
            except (RuntimeError,ValueError,OSError,AssertionError) as error:
                print('Inspect 135',type(error).__name__,flush=True)
            finally:
                worker.close()
            watch.run(key)
            return
    finally:
        waiter.close()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Verification required')
    configure()
    key = sha(RUNNER)
    if not sys.argv[1:]:
        print(key,previous()[0])
        for n in FRESH:
            print(n,watch.candidate(n)[0]['id'],watch.fresh(n))
    elif sys.argv[1:]==['--once',key]:
        for n in FRESH:
            watch.candidate(n)
        once(key)
    else:
        raise SystemExit('No arguments for inspection, or --once and the reviewed source hash')
