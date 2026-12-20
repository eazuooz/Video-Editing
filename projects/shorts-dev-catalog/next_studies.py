"""Collect independent video samples and exercise numbered lab pilots, once per input."""
from pathlib import Path
import sys
import time
import subprocess

from series import D, P, Q, R, W, O, read, store, sha, disk, guard, reserve
import run_remaining as queue
import assembly100 as assembly
import study_queue as studies

SCOUT = P/'trials/111-115-media-search-v1.json'
SCOUT_SHA = 'fd14b5a189706ec2256aa7785d9d1d9032b660e849ce1424d25418d2aba431be'
# Folder suffixes are derived from the pilot input, including its full code.
PILOTS = {113:('basin113-df24547df8b136ef',179),
          114:('tank114-725054557941cc80',142),
          115:('sand115-fa3ffe0e0414cb7a',169)}
MEDIA = {111:'-cz1Pf-ppCc',112:'ytCulODDO9Q',113:'GqMVf_Q5nNE',115:'qFxByrCNwNs'}
TASKS = ['111','112','113','115','118'] + ['pilot'+str(n) for n in PILOTS]
ACTIVE = W/'next-studies-worker.json'
WAIT = W/'next-studies-wait.json'


def inputs(n):
    if not __debug__ or sha(SCOUT)!=SCOUT_SHA:
        raise ValueError('Checks disabled or source study changed')
    src = read(SCOUT)
    assert all(sha(P/k)==v for k,v in src['methods'].items())
    assert src['queue']==sha(P/'queue.json')
    assert all(sha(P/k)==v for k,v in read(P/'trials/remaining98-programs.json').items())
    disk()
    assert n in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(n)
    assert not (O/str(n)/'captioned.mp4').exists() and not (P/f'delivery/{n}.json').exists()
    assert not (P/f'plans/{n}.json').exists()
    return src


def candidate(n):
    if n==118:
        import acquire118
        return acquire118.current()
    entry = read(SCOUT)['newSources'][str(n)]
    key = entry['id']
    assert MEDIA[n] == key
    assert sha(P/f'drafts/{n}-pilot.json')==entry['draft'] and sha(P/f'trials/{n}-lead.json')==entry['prior']
    assert all(sha(D/'game'/k)==v for k,v in entry['queries'].items())
    src = Q/'leads'/str(n)/(key+'.json')
    assert sha(src)==entry['source']
    data = read(src)
    assert not data['approved'] and data['id']==key and data['duration']<=2400
    assert data['license']=='Creative Commons Attribution license (reuse allowed)'
    assert data['formats'] and all(data[k]==v for k,v in entry['metadata'].items())
    assert not any(read(p).get('clip')==key for p in (P/'plans').glob('*.json'))
    return data


def original(n, src):
    folder = D/'game'/src['id']
    path = folder/'evidence.json'
    if not path.exists():
        if n==118 or folder.exists():
            raise ValueError('Inspect earlier media request')
        from cc_sources import fetch
        with reserve(f'candidate-{n}'):
            assert not queue.stop.exists() and not folder.exists()
            assert candidate(n)==src
            fetch(str(n),src['id'])
    data = read(path)
    assert all(data[k]==src[k] for k in ['id','title','author','license','url'])
    stream, = data['probe']['streams']
    assert stream['codec_type']=='video' and (stream['width'],stream['height'])==(1920,1080)
    assert not data['publicUseConfirmed']
    target = folder/data['name']
    assert target.resolve().parent==folder.resolve() and sha(target)==data['sha256']
    return path, data


def samples(n):
    from survey import game
    from fractions import Fraction
    inputs(n)
    src = candidate(n)
    record,data = original(n,src)
    if queue.stop.exists():
        return
    end = int(float(data['probe']['format']['duration']))-1
    assert end>64
    root = Q/str(n)
    pattern = 'survey-'+data['id']+'-*.json'
    if not list(root.glob(pattern)):
        game(n,data['id'],'1',str(end),str(Fraction(end-1,64)))
    proof, = root.glob(pattern)
    result = read(proof)
    assert result['id']==data['id'] and result['file']==data['sha256']
    assert not result['continuous'] and len(result['times'])==64
    assert sha(proof.with_suffix('.jpg'))==result['sheet']
    pts = [r['pts'] for r in result['times']]
    assert all(b>a for a,b in zip(pts,pts[1:]))
    print('Source and 64 samples',n,sha(record),proof.name,sha(proof),flush=True)


def prepare(task):
    if task not in TASKS:
        raise ValueError('Unknown scope')
    n = int(task.removeprefix('pilot'))
    inputs(n)
    if task.startswith('pilot'):
        pilot = __import__(task)
        name, size = PILOTS[n]
        key, cfg, _, _ = pilot.prepare()
        assert name.endswith('-'+key) and cfg['count']==size and cfg['driver']==sha(P/(task+'.py'))
        return n, name, P/(task+'.py'), 'pilot'
    return n, candidate(n)['id'], Path(__file__), task


def receipt(task):
    return Q/task.removeprefix('pilot')/('study-'+task+'-'+SCOUT_SHA[:14]+'-start.json')


def started(task):
    if receipt(task).exists():
        return True
    n = int(task.removeprefix('pilot'))
    root = Q/str(n)
    if task.startswith('pilot'):
        name = PILOTS[n][0]
        return any(W.glob(name+'*')) or any(root.glob(name+'*'))
    key = MEDIA.get(n,'XYCm3En92_E')
    return any(root.glob('survey-'+key+'-*'))


def ready(g):
    return not assembly.WAIT.exists() and not studies.WAIT.exists() and studies.idle(g)


def run(task,g):
    worker = g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        n,key,program,arg = prepare(task)
        if started(task) or not assembly.permitted(g):
            return
        assert read(queue.state)['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
        store(receipt(task),dict(at=time.time(),method=sha(Path(__file__)),key=key,
                                 episode=n,worker=sha(program),action=arg))
        child = subprocess.Popen([sys.executable,'-B','-u','-X','utf8',program,arg],
                                 cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(child.pid),episode=n)
        finally:
            code=child.wait()
        worker.update(child=None)
        if code:
            raise RuntimeError(f'Inspect {task}, code {code}')
        if task.startswith('pilot'):
            proof = read(Q/str(n)/(key+'-check.json'))
            assert len(proof['frames'])==PILOTS[n][1] and not proof['flags']
            assert not any(proof[k] for k in ['visualReview','humanApproved','finalCapture'])
        print(time.ctime(),'Ended',task,flush=True)
    finally:
        worker.close()


def follow():
    g = guard()
    ticket = g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for task in TASKS:
            while assembly.permitted(g):
                if started(task):
                    break
                if ready(g):
                    try:
                        run(task,g)
                    except (AssertionError,RuntimeError,OSError,ValueError) as issue:
                        print('Inspect',task,type(issue).__name__,flush=True)
                    break
                time.sleep(15)
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:
        follow()
    elif not sys.argv[1:]:
        for task in TASKS:
            print(prepare(task)[:2],started(task))
    elif len(sys.argv)==2 and sys.argv[1] in TASKS and sys.argv[1].isdigit():
        task=sys.argv[1]
        if not guard().alive(read(ACTIVE)) or read(receipt(task))['method']!=sha(Path(__file__)):
            raise RuntimeError('Requires the active study session')
        samples(int(task))
    else:
        raise ValueError('Expected --once or no arguments')
