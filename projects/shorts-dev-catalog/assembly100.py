"""Finish the checked 100 timeline through preview in the existing catalog session."""
from pathlib import Path
import sys
import subprocess
import time

from series import W, P, Q, O, R, disk, sha, read, store, guard
import run_remaining as queue
import study_queue as studies
import queued_pilots as pilots

ROOT = Q/'100'
GATE = P/'trials/100-voice-gate.json'
STEPS = (
    ('film100.py', '', '7db46d8fa38a7b5ee15b06d2a675745384628ec70d14a2fae91eccd69529b1a7', 'capture-film100-*-4a39bc1552e6.json'),
    ('rush100.py', '--render', 'a99bc7c53a6068be1aeed278470c23c4bc5826481a92e32d0865c13c0eebb263', 'rush100-c770ba2407a006b3.json'),
    ('review100.py', '', 'd8af159f42f1a1d5605dc58bb0bfa2e23be532559fe5ef061819ce09b9c3d3bd', 'edition-*/inspection.json'),
    ('edit100.py', 'mix', 'a3e348d047bcad4e453fa67e028cf6f462626c1da533943225d52b3421a1ecfd', 'edition-*/levels.json'),
    ('edit100.py', 'preview', 'a3e348d047bcad4e453fa67e028cf6f462626c1da533943225d52b3421a1ecfd', 'edition-*/preview.json'),
)
WAIT = W/'assembly100-wait.json'
ACTIVE = W/'assembly100-worker.json'


def check_scope():
    if not __debug__:
        raise RuntimeError('Checks disabled')
    assert sha(P/'run_remaining.py') == 'f51a85e2073475e995ad038460c51a27139f79992dc8ce0f23618e007ebdd752'
    assert sha(GATE) == '02b597c501c2f75aaab2295f263171d3ab9c38fbe56c918d50a00a655d58fde8'
    gate = read(GATE)
    assert sha(P/'plans/100.json') == gate['plan'] and gate['acceptedRaw'] and gate['holds']==[]
    assert sha(ROOT/gate['timingPath']) == gate['timing']
    assert 100 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(100)
    assert not (O/'100/captioned.mp4').exists() and not (P/'delivery/100.json').exists()
    for name, _, digest, _ in STEPS:
        assert sha(P/name) == digest
    disk()


def result(index):
    matches = list(ROOT.glob(STEPS[index][-1]))
    if not matches:
        return None
    path, = matches
    data = read(path)
    gate = read(GATE)
    if index == 0:
        assert data['inputs']['voiceGate'] == sha(GATE) and len(data['hashes']) == gate['nativeImages']
    elif index == 1:
        assert data['voiceGate'] == sha(GATE) and len(data['frames']) == gate['gameFrames']
    elif index == 2:
        assert read(P/'trials/100-assembly-source-v1.json')['grid']['sha256'] == sha(path)
    elif index == 3:
        assert data['plan'] == gate['plan'] and len(data['items']) == 70
    else:
        assert data['inputs'] == sha(path.parent/'inputs.json') and len(data['images']) == 140
    return path


def permitted(g):
    return (queue.session.exists() and g.alive(read(queue.session)) and not queue.stop.exists())


def launch(index, g):
    worker = g.SingleWorker(path=ACTIVE)
    worker.acquire()
    try:
        check_scope()
        assert permitted(g) and not studies.WAIT.exists() and not pilots.WAIT.exists()
        assert all(result(k) for k in range(index))
        if result(index):
            return
        name, arg, digest, _ = STEPS[index]
        launchfile = ROOT/f'assembly-{sha(GATE)[:16]}-{index}-launch.json'
        if launchfile.exists():
            raise FileExistsError(launchfile)
        if index == 0:
            assert not list(ROOT.glob('van100-d17d81ed484b89de*')) and not list(W.glob('van100-d17d81ed484b89de*'))
        if index == 1:
            assert not (W/'rush100-c770ba2407a006b3').exists()
        store(launchfile, dict(driver=sha(Path(__file__)), method=digest, mode=arg,
                               gate=sha(GATE), at=time.time()))
        args = [sys.executable, '-B','-u','-X','utf8',P/name]
        if arg:
            args.append(arg)
        print(time.ctime(),name,arg,flush=True)
        process = subprocess.Popen(args,cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            worker.update(child=g.identity(process.pid), step=index)
        finally:
            code = process.wait()
        worker.update(child=None)
        if code:
            raise RuntimeError(f'{name} ended with {code}')
        output = result(index)
        assert output is not None
        print(time.ctime(),output.name,sha(output),flush=True)
    finally:
        worker.close()


def main():
    check_scope()
    if not sys.argv[1:]:
        for i, step in enumerate(STEPS):
            print(step[:2], result(i))
        return
    if sys.argv[1:] != ['--once']:
        raise ValueError('Expected --once or no arguments')
    g = guard()
    task = g.SingleWorker(path=WAIT)
    task.acquire()
    try:
        for index in range(len(STEPS)):
            if result(index):
                continue
            while permitted(g):
                if not studies.WAIT.exists() and studies.idle(g):
                    launch(index, g)
                    break
                time.sleep(12)
            else:
                return
    finally:
        task.close()


if __name__=='__main__':
    main()
