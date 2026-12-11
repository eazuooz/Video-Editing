"""Finish the finite identified voice repairs after the active narration batch.

Waits without allocating GPU memory. Existing generation/audit workers keep
ownership. No recurrence, publication, editing, or automatic voice approval.
"""
import os, subprocess, sys, time, traceback
from datetime import datetime, timezone
from config import HERE, ROOT, load, save, sha

STATE = HERE / 'local/voice-repair-progress.json'


def update(stage, **fields):
    prior = load(STATE) if STATE.exists() else {}
    prior.update(stage=stage, **fields, updatedUtc=datetime.now(timezone.utc).isoformat(),
                 humanListened=False, youtubeAuthorized=False)
    save(STATE, prior); print(stage, flush=True)


def child(script, *arguments):
    result = subprocess.run([sys.executable, '-u', '-X', 'utf8', str(HERE / script), *arguments],
        cwd=ROOT, creationflags=subprocess.CREATE_NO_WINDOW)
    assert result.returncode == 0, (script, arguments, result.returncode)


def main():
    assert not STATE.exists(), 'An existing repair run must be inspected before resuming.'
    deadline = time.monotonic() + 5 * 3600
    queue = load(HERE / 'local/voice-retake-queue.json')
    update('waiting-for-active-DS08-DS18-generation')
    while True:
        batch = load(HERE / 'local/voice-batch-progress.json')
        assert batch['requestedEpisodes'] == [f'DS{i:02}' for i in range(8, 19)]
        if batch['status'] == 'voice-generation-complete':
            break
        assert batch['status'] == 'running', ('Generation needs inspection', batch['status'])
        assert time.monotonic() < deadline, 'Finite wait expired; no worker interrupted.'
        time.sleep(20)
    audit = load(HERE / 'local/voice-audit-progress.json')
    assert audit['activeEpisode'] not in ['DS03', 'DS04', 'DS08'], 'Do not replace an audio input currently being recognized.'
    update('generating-DS03-disposable-lead-in-candidate')
    child('DS03/repair_opening.py', 'generate')
    completed = []
    for episode in ['DS04', 'DS08']:
        rows = [r for r in queue['rows'] if r['episode'] == episode]
        for row in rows:
            assert sha(HERE / episode / 'narration.json') == row['narrationSha256']
            sid = row['paragraphId'].split('-')[0]
            assert sha(HERE / 'local' / episode / 'voice/chunks' / (sid + '-scene.wav')) == row['currentSceneSha256']
        update('retaking-same-script-passages', activeEpisode=episode, completedRetakes=completed)
        child('voice_paragraph_worker.py', episode, '--retake', *[r['paragraphId'] for r in rows])
        completed.append(episode)
    update('waiting-for-existing-CPU-readback', completedRetakes=completed, activeEpisode=None)
    while load(HERE / 'local/voice-audit-progress.json')['status'] == 'running':
        assert time.monotonic() < deadline, 'Finite audit wait expired.'
        time.sleep(20)
    update('recognizing-DS03-candidate-before-adoption')
    child('DS03/repair_opening.py', 'candidate')
    update('checking-replacement-paragraphs')
    from audit_voice_batch import inspect
    recognizer = []
    for episode in completed:
        inspect(episode, recognizer)
    update('repair-candidates-ready-for-text-review', candidateAdopted=False, completedRetakes=completed)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        error = traceback.format_exc(); update('requires-inspection', error=error)
        raise
