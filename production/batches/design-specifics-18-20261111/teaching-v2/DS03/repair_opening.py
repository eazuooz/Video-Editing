"""Same-script first-word repair with a disposable spoken lead-in.

The lead-in is never publication content. Preserve the full generated take,
measure a quiet cut before the intended opening, and recognize the candidate
independently before any explicit adoption. No video or platform actions.
"""
import argparse, copy, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import HERE, ROOT, load, save, sha

WORK = HERE / 'local/DS03'
REPAIR = WORK / 'opening-repair-v3'
LEAD = '점프의 움직임을 이어서 살펴보겠습니다.'


def prepare():
    assert load(HERE / 'revision.json')['currentScreenShareEndedConfirmed'] is True
    assert load(WORK / 'preflight.json')['narrationSha256'] == sha(HERE / 'DS03/narration.json')
    narration = load(HERE / 'DS03/narration.json')
    line = next(s for s in narration['scenes'] if s['id'] == '06')['lines'][0]
    assert line.startswith('지금까지의 계산은')
    manifest = copy.deepcopy(load(WORK / 'tts-manifest.json'))
    script = REPAIR / 'script.json'
    save(script, {'scenes': [{'id': '01', 'title': 'Isolated opening repair', 'lines': [LEAD + ' ' + line]}]})
    manifest['paths']['script'] = script.relative_to(ROOT).as_posix()
    manifest['tts']['outputDir'] = (REPAIR / 'generated').as_posix()
    manifest['tts']['filenameStem'] = 'ds03-opening-full'
    save(REPAIR / 'manifest.json', manifest)
    save(REPAIR / 'plan.json', dict(originalNarrationSha256=sha(HERE / 'DS03/narration.json'),
        targetText=line, discardedLeadIn=LEAD, paragraphId='06-01', originalTakeSha256=sha(WORK / 'voice/paragraph-takes/chunks/06-01-scene.wav'),
        status='prepared-same-script-repair', humanListened=False))


def generate():
    prepare()
    result = subprocess.run([sys.executable, '-u', '-X', 'utf8', str(ROOT / 'qwen3-tts/render_narration.py'),
        '--project', 'design-specifics-03-teaching-v2', '--manifest', str(REPAIR / 'manifest.json'),
        '--device', 'cuda:0', '--batch-size', '1'], cwd=ROOT, creationflags=subprocess.CREATE_NO_WINDOW)
    assert result.returncode == 0


def candidate():
    os.environ['CUDA_VISIBLE_DEVICES'] = ''
    import numpy as np, soundfile as sf
    from audit_voice_batch import initialize, normalized, differences
    plan = load(REPAIR / 'plan.json')
    full = REPAIR / 'generated/chunks/01-scene.wav'
    audio, rate = sf.read(full, dtype='float32')
    recognize = initialize()
    proof_path = REPAIR / 'full-asr.json'
    if proof_path.exists() and load(proof_path)['audioSha256'] == sha(full):
        result = load(proof_path)['asr']
    else:
        result = recognize(str(full), generate_kwargs={'language': 'korean', 'task': 'transcribe'}, return_timestamps='word', batch_size=1)
        save(proof_path, dict(audioSha256=sha(full), asr=result, humanListened=False))
    words = result['chunks']; lookup = []; text = ''
    for i, word in enumerate(words):
        part = normalized(word['text']); text += part; lookup.extend([i] * len(part))
    offset = text.find('지금까지의계산은')
    assert offset >= 0, ('Opening not recognized; preserve take, no adoption', result['text'])
    index = lookup[offset]; assert index > 0
    prior_end = words[index - 1]['timestamp'][1]; start = words[index]['timestamp'][0]
    assert prior_end is not None and start is not None and 0 < prior_end <= start
    # Select a 20ms quiet window between the recognized lead-in and target.
    a, b, width = round(prior_end * rate), round(start * rate), round(.02 * rate)
    assert b - a >= width, ('No safely separated lead-in boundary', prior_end, start)
    locations = np.arange(a, b - width + 1, max(1, rate // 1000))
    energies = np.array([np.sqrt(np.mean(audio[j:j + width] ** 2)) for j in locations])
    cut = int(locations[int(np.argmin(energies))])
    assert float(np.min(energies)) < .02, 'Lead-in boundary is not quiet enough'
    trimmed = audio[cut:].copy()
    fade = round(.005 * rate); trimmed[:fade] *= np.linspace(0, 1, fade)
    trimmed = np.concatenate([np.zeros(round(.12 * rate), dtype=np.float32), trimmed])
    output = REPAIR / '06-01-candidate.wav'; sf.write(output, trimmed, rate, subtype='FLOAT')
    check = recognize(str(output), generate_kwargs={'language': 'korean', 'task': 'transcribe'}, return_timestamps='word', batch_size=1)
    score, edits = differences(plan['targetText'], check['text'])
    save(REPAIR / 'candidate-review.json', dict(candidatePath=str(output), candidateSha256=sha(output),
        originalNarrationSha256=plan['originalNarrationSha256'], fullTakePath=str(full), fullTakeSha256=sha(full),
        discardedLeadIn=LEAD, cutSample=cut, sampleRate=rate, prependedSilenceSeconds=.12,
        boundaryQuietRms=float(np.min(energies)), expected=plan['targetText'], recognized=check['text'], asr=check,
        comparisonScore=score, differences=edits, firstPhraseRecognized=normalized(check['text']).startswith('지금까지의계산은'),
        humanListened=False, adopted=False, status='candidate-awaiting-full-text-review'))
    print(check['text'], flush=True); print('Comparison', score, edits, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('stage', choices=['prepare', 'generate', 'candidate'])
    {'prepare': prepare, 'generate': generate, 'candidate': candidate}[p.parse_args().stage]()
