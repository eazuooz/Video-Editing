"""Start the first 106 narration in one process, under the live catalog session."""
import hashlib
import json
import re
import sys
import time

import assembly100
import narrate
import restore103
import run_remaining as queue
from series import A, O, P, Q, R, W, approved, disk, guard, prev, read, sha

SOURCE = P/'trials/106-voice-source-v1.json'
PLAN = P/'plans/106.json'
TRIAL = P/'trials/106.json'
ROOT = Q/'106'
DEST = A/'106'
START = ROOT/'voice-start-1.json'
WAIT = W/'voice106-wait.json'
ACTIVE = W/'voice106-worker.json'
PRIORITY = ('recut100-load', 'paired100', 'assembly103')
MAX_WAIT = 6*3600
ACK_WAIT = 75  # run_remaining sleeps up to 45 seconds while awaiting inputs.
ENGINE = 'cde46536ba7f4050b2677c3d8d12379d447675b353cf7b843441049abd7489dc'
ARCHIVE = W/'voices'/ENGINE/'render_narration.py'
BASE = A/'103/profile.json'
PINS = {
    'trials/remaining98-programs.json': '8e9eaa602286fa35e74cbb046ef9c2a424b2029be2acf3f06344b16a63ce7a41',
    'restore103.py': '88c5b6d3c687b756a5566ae902ceca6ed464b258eeb3604ffa287cfdd69332db',
    'assembly100.py': '3c3212fe58a492c8ca696433f86f5da513813e4e0493e29ad3a8c49b9300a92d',
    'study_queue.py': '6f9d38386e81d1ca2364170c138b6d207b44c301cfed8e65c9c1f9815fb1747a',
    'queued_pilots.py': '2af8c4c7a4c3eb7dc9d1f0296f212bbea70c41eb523525df12cd6299ccf47d75',
    'catalog_reuse.py': '6261066d6f9911cf60c2a580e39b791b9b269552c957ea995a441e76a196fe0f',
}


def serialized(value):
    # Exactly series.store's bytes, including its LF on Windows.
    return (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sources(key):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    raw = SOURCE.read_bytes()
    if digest(raw) != key:
        raise ValueError('Expected the reviewed 106 source SHA-256')
    doc = json.loads(raw)
    if doc['n'] != 106 or not re.fullmatch('[0-9a-f]{64}', doc['plan']):
        raise ValueError('Wrong episode or plan')
    if not {'lock106.py', 'voice106.py'} <= doc['programs'].keys():
        raise ValueError('Missing launch or lock pin')
    for pins in (PINS, read(P/'trials/remaining98-programs.json'), doc['programs']):
        for name, expected in pins.items():
            path = P/name
            if not path.resolve().is_relative_to(P.resolve()) or sha(path) != expected:
                raise ValueError('Changed program '+name)
    return doc['plan']


def profile():
    if (sha(BASE) != '25302104126dba09426d15b3af7dcbd9675983ea0364983c132b92efca467d74'
            or sha(ARCHIVE) != ENGINE or restore103.engine != ENGINE):
        raise ValueError('Inspect the archived voice inputs')
    cfg = read(BASE)
    old = read(prev/'voice.json')['config']
    assert cfg == dict({k: v for k, v in old.items() if k != 'lines'},
                       batchSize=1, maxAttempts=2, maxNewTokens=4096)
    refs = read(approved.APPROVED)['inputs']
    for key, suffix in (('reference', '.wav'), ('referenceText', '.ko.txt')):
        assert sha(R/'shared/voice-reference'/('reference-15-35s'+suffix)) == cfg[key] == refs[key]
    assert (R/'qwen3-tts/models'/cfg['model']).is_dir()
    return cfg


def scope():
    if 106 not in queue.scope_check(read(O/'status.json')) or queue.sibling_exists(106):
        raise ValueError('106 unavailable in this catalog')
    if (P/'delivery/106.json').exists() or (O/'106').exists():
        raise FileExistsError('Preserve existing production')
    if any(r['job'][:2] == [106, 'narrate.py'] for r in read(queue.state)['attempts']):
        raise FileExistsError('The catalog already attempted this narration')


def clean_start():
    scope()
    if (any(p.exists() for p in (PLAN, TRIAL, ROOT/'pilot.json', START))
            or any(next(ROOT.glob(pattern), None) for pattern in ('voice*', 'blind-*', 'monitor-*'))
            or (DEST.exists() and any(DEST.iterdir()))):
        raise FileExistsError('Review prior 106 inputs, audio or attempt')


def check(key):
    plan = sources(key)
    clean_start()
    cfg = profile()
    import lock106
    proposal = lock106.proposal()
    if (proposal['n'] != 106 or proposal['status'] != 'locked'
            or digest(serialized(proposal)) != plan):
        raise ValueError('Proposal differs from the reviewed plan')
    return plan, cfg


def session(g):
    if not assembly100.permitted(g):
        raise RuntimeError('No permitted remaining98 session')
    record = read(queue.session)
    if not g.ours(record) or not g.alive(record):
        raise RuntimeError('Unrecognized catalog session')
    return record['token'], record['pid'], record['createTime']


def priority():
    return any((W/(name+'-wait.json')).exists() for name in PRIORITY)


def clear(g, identity):
    if session(g) != identity:
        raise RuntimeError('Catalog session changed')
    return (not priority() and read(queue.session)['child'] is None
            and not any(p != ACTIVE for p in W.glob('*worker.json'))
            and not any(p != queue.session for p in W.glob('*-session.json'))
            and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
            and not g.LEASE.exists())


def acknowledged(g, identity, deadline):
    # We came only from waiting-for-verified-inputs. Require a transition
    # while holding ACTIVE. studies.idle() here would wait on our own ticket.
    until = min(deadline, time.monotonic()+ACK_WAIT)
    while time.monotonic() < until and clear(g, identity):
        mode = read(queue.state)['mode']
        if mode == 'waiting-for-current-worker':
            return True
        if mode != 'waiting-for-verified-inputs':
            return False
        time.sleep(2)
    return False


def create(path, value):
    with path.open('xb') as f:
        f.write(serialized(value))


def start(key, plan, cfg, g, identity):
    import lock106
    if 'render_narration' in sys.modules:
        raise RuntimeError('Use a fresh Python process')
    raw = ARCHIVE.read_bytes()
    if digest(raw) != ENGINE:
        raise ValueError('Voice archive changed')
    # The existing verified copy is already on D. No git, CLI engine rewrite
    # or child interpreter. narrate.run imports this process's module.
    restore103.bind(raw)
    if not clear(g, identity) or g.busy_reason():
        raise RuntimeError('Resources changed before lock')
    clean_start()
    assert sources(key) == plan and read(queue.state)['mode'] == 'waiting-for-current-worker'
    create(START, dict(n=106, source=key, plan=plan, engine=ENGINE,
                       driver=sha(P/'voice106.py'), at=time.time()))
    # Reserve the exact profile before publishing the plan. Even a crash
    # during lock leaves a nonempty audio directory, so queue.ready skips
    # automatic narration until an explicit review of the failed attempt.
    DEST.mkdir(exist_ok=True)
    create(DEST/'profile.json', cfg)
    lock106.lock()
    scope()
    assert sources(key) == plan == sha(PLAN) == read(TRIAL)['lockedPlan']
    assert read(TRIAL)['pilotSha'] == sha(ROOT/'pilot.json')
    assert read(ROOT/'pilot.json')['planSha'] == plan
    assert read(DEST/'profile.json') == cfg == profile()
    assert set(DEST.iterdir()) == {DEST/'profile.json'}
    assert not narrate.proofpath(106, plan).exists()
    if (not clear(g, identity) or read(queue.state)['mode'] != 'waiting-for-current-worker'
            or g.busy_reason()):
        raise RuntimeError('Inspect 106 launch after interruption')
    narrate.run(106)  # owns series.reserve and its separate worker.json/lease
    doc = narrate.verify(106, plan)
    assert doc['profile'] == cfg and doc['approved'] is False
    assert not doc['asrChecked'] and not doc['listened']
    assert doc['samples'] == sum(item['samples'] for item in doc['items']) > 0
    print('Raw 106 takes', len(doc['items']), sha(narrate.proofpath(106, plan)), flush=True)


def once(key):
    plan, cfg = check(key)
    disk()
    g = guard()
    identity = session(g)
    if WAIT.exists() or ACTIVE.exists():
        raise FileExistsError('Inspect existing 106 worker')
    ticket = g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        deadline = time.monotonic()+MAX_WAIT
        while time.monotonic() < deadline:
            if session(g) != identity:
                raise RuntimeError('Catalog restarted')
            if not priority() and assembly100.studies.idle(g):
                worker = g.SingleWorker(path=ACTIVE)
                worker.acquire()
                try:
                    if acknowledged(g, identity, deadline):
                        if check(key) != (plan, cfg):
                            raise ValueError('Reviewed inputs changed')
                        disk()
                        if (time.monotonic() < deadline and clear(g, identity)
                                and not g.busy_reason() and read(WAIT) == ticket.record
                                and read(ACTIVE) == worker.record):
                            return start(key, plan, cfg, g, identity)
                finally:
                    worker.close()
            time.sleep(10)
        raise TimeoutError('No protected voice window in six hours')
    finally:
        ticket.close()


if __name__ == '__main__':
    if not sys.argv[1:]:
        if not SOURCE.is_file():
            raise SystemExit('Awaiting reviewed source '+str(SOURCE))
        key = sha(SOURCE)
        print('Reviewed source', key, 'plan', check(key)[0])
    elif len(sys.argv) == 3 and sys.argv[1] == '--once':
        once(sys.argv[2].lower())
    else:
        raise SystemExit('Omit arguments to check or supply --once and the 106 voice source SHA-256')
