"""Finish the explicitly authorized finite DS capture/narration handoff.

Wait for the known current DS03 worker, retain all successful takes, record the
DS02 single-paragraph correction, capture the selected native queues, then
resume DS04–DS18 narration. This does not edit or publish final videos, approve
any result, start another batch, or install a recurring automation.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import psutil

from config import HERE, ROOT, REVISION, load, paths, save, sha
from native_capture_window import inspect

OWNER = 'ds-teaching-v2-current-chat'
GATE = HERE / 'local/native-capture-handoff.json'
STATE = HERE / 'local/native-voice-chain-progress.json'
LOCK = HERE / 'local/native-voice-chain-lock.json'
LEASE = ROOT / 'shared/output/GPU_HANDOFF.json'
BATCH = HERE / 'local/voice-batch-progress.json'
REMAINING = [f'DS{i:02}' for i in range(4, 19)]
EXPECTED_DS02 = '85078c55b27ca292d8ac65673cdcf73d0f52f1bb45ca75a496e8953f6b07f918'


def alive(pid, created):
    try:
        return abs(psutil.Process(pid).create_time() - created) < .01
    except psutil.NoSuchProcess:
        return False


def validate_gate():
    gate = load(GATE)
    assert gate['owner'] == OWNER and gate['holdEpisodes'] == REMAINING
    revision = load(REVISION)
    assert revision['currentScreenShareEndedConfirmed'] is True
    assert not revision['youtubeAuthorized']
    return sha(GATE)


def plan(queues):
    gate_hash = validate_gate()
    source, work, _ = paths('DS02')
    assert sha(source / 'narration.json') == EXPECTED_DS02
    ledger = load(work / 'voice/paragraph-takes/input-ledger.json')['takes']
    script = load(source / 'narration.json')
    import hashlib
    changed = []
    retained = {}
    for scene in script['scenes']:
        for index, line in enumerate(scene['lines'], 1):
            key = f"{scene['id']}-{index:02}"
            take = work / f'voice/paragraph-takes/chunks/{key}-scene.wav'
            assert take.is_file() and ledger[key]['audioSha256'] == sha(take)
            text_hash = hashlib.sha256(line.encode('utf8')).hexdigest()
            if ledger[key]['textSha256'] != text_hash:
                changed.append(key)
            else:
                retained[str(take)] = sha(take)
    assert changed == ['13-01'], changed
    selected = [inspect(path) for path in queues]
    assert len(selected) == 2
    assert {job['slug'] for job in selected[0][1]['jobs']} == {'DS02'}
    assert {job['slug'] for job in selected[1][1]['jobs']} == {f'DS{i:02}' for i in range(3, 19)}
    return dict(gateSha256=gate_hash, retainedTakes=retained,
                queues=[str(path) for path, _ in selected],
                queueSha256=[sha(path) for path, _ in selected])


def run(args):
    prepared = plan(args.queues)
    if args.dry_run:
        print(json.dumps(dict(status='validated-no-worker-started', retainedTakes=len(prepared['retainedTakes']),
                              correctedParagraph='13-01', queues=prepared['queues'],
                              remainingVoice=REMAINING), ensure_ascii=False), flush=True)
        return
    me = psutil.Process()
    token = f'{me.pid}:{me.create_time()}'
    lock = dict(owner=OWNER, token=token, pid=me.pid, createTime=me.create_time())
    with LOCK.open('x', encoding='utf8') as output:
        json.dump(lock, output)
    state = dict(scope='Finite DS02 correction, DS02–DS18 native capture and DS04–DS18 narration',
                 status='waiting-for-current-ds03', knownWorker=dict(pid=args.wait_pid, createTime=args.wait_created),
                 plan=prepared, completed=[], finalVideoApproved=False, humanListened=False,
                 platformMutation=False, recurringAutomation=False)

    def checkpoint(status, **fields):
        state.update(status=status, updatedUtc=datetime.now(timezone.utc).isoformat(), **fields)
        save(STATE, state)
        print(status, flush=True)

    def child(script, *arguments, log_name):
        log = HERE / 'local' / log_name
        assert not log.exists(), f'Preserve the existing log before any retry: {log}'
        environment = os.environ.copy()
        for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
            environment[key] = '2'
        environment['TEMP'] = environment['TMP'] = str(HERE / 'local/chain-temp')
        Path(environment['TEMP']).mkdir(exist_ok=True)
        with log.open('xb') as output:
            process = subprocess.run([sys.executable, '-u', '-X', 'utf8', str(HERE / script), *arguments],
                cwd=ROOT, env=environment, stdout=output, stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW)
        assert process.returncode == 0, (script, process.returncode, str(log))

    try:
        checkpoint('waiting-for-current-ds03')
        deadline = time.monotonic() + 12 * 3600
        while alive(args.wait_pid, args.wait_created):
            assert sha(GATE) == prepared['gateSha256']
            assert time.monotonic() < deadline, 'Current worker wait expired; no process was interrupted.'
            time.sleep(20)
        # The known worker exits immediately before its parent records the
        # expected DS04 handoff. Allow bookkeeping time without touching it.
        for _ in range(30):
            batch = load(BATCH)
            if batch.get('activeEpisode') == 'DS04' and batch.get('exitCode') == 86:
                break
            time.sleep(2)
        assert batch.get('activeEpisode') == 'DS04' and batch.get('exitCode') == 86, batch.get('status')
        done = [item for item in batch['completed'] if item['episode'] == 'DS03']
        assert len(done) == 1
        source, work, _ = paths('DS03')
        assert load(work / 'voice/chunk-inputs.json')['narrationSha256'] == sha(source / 'narration.json')
        assert not LEASE.exists(), 'Existing GPU lease preserved; chain stopped.'
        assert validate_gate() == prepared['gateSha256']
        state['completed'].append(dict(stage='DS03-existing-worker', evidence=done[0]))
        checkpoint('correcting-ds02-paragraph-13-01')
        # Revalidate changed paragraph identity immediately before the job.
        assert plan(args.queues) == prepared
        child('voice_paragraph_worker.py', 'DS02', log_name='chain-ds02-retake-20261211.log')
        for take, digest in prepared['retainedTakes'].items():
            assert sha(take) == digest, ('Retained paragraph changed', take)
        _, work, _ = paths('DS02')
        state['completed'].append(dict(stage='DS02-single-paragraph-retake', retainedTakes=len(prepared['retainedTakes']),
                                      correctedTakeSha256=sha(work / 'voice/paragraph-takes/chunks/13-01-scene.wav')))
        checkpoint('capturing-native-unity-scenes')
        for path, digest in zip(prepared['queues'], prepared['queueSha256']):
            assert sha(path) == digest
        child('native_capture_window.py', *prepared['queues'], log_name='chain-native-capture-20261211.log')
        native = load(HERE / 'local/native-window-progress.json')
        assert native['status'] == 'native-capture-complete-review-pending'
        assert not LEASE.exists()
        state['completed'].append(dict(stage='native-unity-scenes', evidenceSha256=sha(HERE / 'local/native-window-progress.json')))
        assert validate_gate() == prepared['gateSha256']
        archive = HERE / 'local/native-capture-handoff-completed-20261211.json'
        assert not archive.exists()
        save(archive, dict(gate=load(GATE), completedNativeEvidence=sha(HERE / 'local/native-window-progress.json')))
        GATE.unlink()  # Exact owned file/hash checked above; no foreign lock.
        checkpoint('generating-remaining-ds04-ds18-voice')
        child('resume_voice_batch.py', *REMAINING, log_name='chain-remaining-voice-20261211.log')
        batch = load(BATCH)
        assert batch['status'] == 'voice-generation-complete'
        assert [item['episode'] for item in batch['completed']] == REMAINING
        state['completed'].append(dict(stage='DS04–DS18-voice', evidenceSha256=sha(BATCH)))
        checkpoint('assets-generated-editorial-asr-render-review-remain')
    except BaseException as error:
        checkpoint('stopped-with-completed-work-preserved', error=str(error))
        raise
    finally:
        if LOCK.exists() and load(LOCK).get('token') == token:
            LOCK.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--wait-pid', type=int, required=True)
    parser.add_argument('--wait-created', type=float, required=True)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('queues', nargs=2)
    run(parser.parse_args())
