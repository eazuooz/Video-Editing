"""Finite, resumable CPU readback of current DS narration; never approves a voice.

Reuses matching scene ASR, validates assembled PCM against scene samples, and
records differences/level candidates for editorial review. No GPU or render.
"""
import argparse
from datetime import datetime, timezone
import difflib
import os
from pathlib import Path
import re
import sys
import time
import traceback

os.environ['CUDA_VISIBLE_DEVICES'] = ''
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['MKL_NUM_THREADS'] = '2'
from config import EPISODES, HERE, ROOT, load, paths, save, sha
from timing_integrity import validate_voice_timing
import numpy as np
import soundfile as sf

sys.path.insert(0, str(ROOT / 'production/batches/animation-18-20261031/contrast-v5/review-notes-20261110'))
from read_observations import initialize


def normalized(text):
    return re.sub(r'[^가-힣a-z0-9]', '', text.casefold())


def differences(expected, actual):
    a, b = normalized(expected), normalized(actual)
    match = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return match.ratio(), [dict(kind=op, expected=a[i:j], recognized=b[k:l])
        for op, i, j, k, l in match.get_opcodes() if op != 'equal']


def levels(samples, rate):
    assert samples.ndim == 1 and np.isfinite(samples).all()
    width = round(rate * .05)
    frames = samples[:len(samples) // width * width].reshape(-1, width)
    db = 20 * np.log10(np.maximum(np.sqrt(np.mean(frames ** 2, axis=1)), 1e-10))
    active = db[db > db.max() - 25]
    peak = float(np.max(np.abs(samples)))
    median = float(np.median(active))
    # Interior quiet runs are review candidates, not necessarily bad speech.
    quiet = db < median - 18
    edges = np.diff(np.r_[False, quiet, False].astype(int))
    runs = [dict(startSeconds=round(a * .05, 3), endSeconds=round(b * .05, 3))
            for a, b in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))
            if b - a >= 12 and a > 0 and b < len(db)]
    return dict(activeMedianDbfs=median, peakDbfs=20 * np.log10(max(peak, 1e-10)),
                sampleAtOrAboveFullScale=int(np.count_nonzero(np.abs(samples) >= 1)),
                first20msRms=float(np.sqrt(np.mean(samples[:round(rate * .02)] ** 2))),
                last20msRms=float(np.sqrt(np.mean(samples[-round(rate * .02):] ** 2))),
                interiorQuietCandidates=runs)


def ready(episode):
    source, work, _ = paths(episode)
    manifest = load(work / 'tts-manifest.json')
    voice = work / 'voice' / (manifest['tts']['filenameStem'] + '.wav')
    ledger = work / 'voice/chunk-inputs.json'
    timing = voice.with_suffix('.timing.json')
    if not all(p.exists() for p in (voice, ledger, timing)):
        return False
    return (time.time() - max(p.stat().st_mtime for p in (voice, ledger, timing)) > 5
            and load(ledger)['narrationSha256'] == sha(source / 'narration.json'))


def inspect(episode, recognizer):
    source, work, _ = paths(episode)
    manifest = load(work / 'tts-manifest.json')
    voice = work / 'voice' / (manifest['tts']['filenameStem'] + '.wav')
    narration = load(source / 'narration.json')
    timing_path = voice.with_suffix('.timing.json')
    timing = load(timing_path)
    integrity = validate_voice_timing(timing, narration, voice, work / 'voice/chunks')
    lock = dict(voiceSha256=sha(voice), narrationSha256=sha(source / 'narration.json'),
                timingSha256=sha(timing_path))
    report_path = work / 'voice-audit.json'
    if report_path.exists():
        prior = load(report_path)
        proofs_current = all(Path(r['asrPath']).is_file() and sha(r['asrPath']) == r['asrSha256']
                             for r in prior.get('scenes', []))
        if all(prior.get(k) == v for k, v in lock.items()) and prior.get('technicalScreenComplete') and proofs_current:
            return prior
        preserved = work / 'voice-audit-history' / (sha(report_path) + '.json')
        if not preserved.exists():
            save(preserved, prior)
    full, rate = sf.read(voice, dtype='float32')
    rows, paragraph_levels = [], []
    for scene in narration['scenes']:
        sid = scene['id']
        path = work / 'voice/chunks' / (sid + '-scene.wav')
        audio, sr = sf.read(path, dtype='float32')
        origin = round(integrity['scenes'][sid]['start'] * rate)
        assembled = full[origin:origin + len(audio)]
        assert sr == rate and len(audio) == len(assembled)
        pcm_method = 'sample-identical-scene-assembly'
        if not np.array_equal(audio, assembled):
            # DS01 predates paragraph FLOAT assembly: the original generic
            # assembler applies the manifest's edge fade then writes PCM16.
            # Accept only that exact documented transformation, not arbitrary
            # gain/alignment tolerance or a changed spoken passage.
            assert timing.get('assembly_mode') != 'measured-paragraph-takes'
            faded = audio.copy()
            count = min(round(rate * manifest['tts']['edgeFadeSeconds']), len(audio) // 2)
            faded[:count] *= np.linspace(0, 1, count, dtype=np.float32)
            faded[-count:] *= np.linspace(1, 0, count, dtype=np.float32)
            assert sf.info(voice).subtype == 'PCM_16'
            error = float(np.max(np.abs(faded - assembled)))
            assert error <= 1 / 32768 + 1e-7, (episode, sid, 'PCM differs beyond declared edge fades/PCM16 quantization', error)
            pcm_method = 'manifest-edge-fades-plus-PCM16-quantization'
        proof_path = work / 'asr' / (sid + '.json')
        proof = load(proof_path) if proof_path.exists() else {}
        digest = sha(path)
        if proof.get('audio_sha256') != digest:
            if proof:
                preserved = work / 'asr/preserved' / (sid + '-' + sha(proof_path) + '.json')
                if not preserved.exists():
                    save(preserved, proof)
            if not recognizer:
                recognizer.append(initialize())
            kwargs = dict(generate_kwargs={'language': 'korean', 'task': 'transcribe'},
                          return_timestamps='word', batch_size=1)
            if len(audio) / sr > 30:
                kwargs.update(chunk_length_s=30, stride_length_s=(3, 3))
            result = recognizer[0](str(path), **kwargs)
            assert result.get('chunks') and sha(path) == digest
            proof = dict(audio_sha256=digest, words=result['chunks'], text=result['text'].strip(),
                         method='Unprompted local Whisper large-v3-turbo CPU; current complete scene PCM',
                         humanListened=False)
            save(proof_path, proof)
        expected = ' '.join(scene['lines'])
        score, edits = differences(expected, proof['text'])
        bad_timestamps, last = [], 0
        for word in proof['words']:
            a, b = word['timestamp']
            if a is None or b is None or not (last - .002 <= a < b <= len(audio) / sr + .03):
                bad_timestamps.append(word)
            if b is not None:
                last = b
        rows.append(dict(scene=sid, audioSha256=digest, pcmAssemblyCheck=pcm_method, asrPath=str(proof_path), asrSha256=sha(proof_path),
                         expected=expected, recognized=proof['text'], comparisonScore=score,
                         differences=edits, invalidTimestamps=bad_timestamps,
                         lexicalReviewPending=bool(edits), humanListened=False))
        for entry in [e for e in timing['entries'] if e['scene_id'] == sid]:
            a, b = round(entry['start'] * rate), round(entry['end'] * rate)
            paragraph_levels.append(dict(scene=sid, paragraph=entry.get('line_index', scene['lines'].index(entry['text'])) + 1,
                                         startSeconds=a / rate, endSeconds=b / rate,
                                         **levels(full[a:b], rate)))
        print(episode, sid, 'ASR comparison', round(score, 4), 'differences', len(edits), flush=True)
    assert sha(voice) == lock['voiceSha256'] and sha(timing_path) == lock['timingSha256']
    medians = [r['activeMedianDbfs'] for r in paragraph_levels]
    report = dict(episode=episode, **lock, durationSeconds=len(full) / rate,
                  technicalScreenComplete=True, textAndListeningApproved=False,
                  humanListened=False, finalMixChecked=False, scenes=rows, paragraphLevels=paragraph_levels,
                  activeMedianRangeDbfs=[min(medians), max(medians)],
                  status='current-PCM-screened-editorial-review-required',
                  method='Current full PCM equals concatenated measured scene PCM; complete unprompted ASR and 50ms level screening. Differences and quiet runs require review, not automatic rejection or approval.',
                  updatedUtc=datetime.now(timezone.utc).isoformat())
    save(report_path, report)
    return report


def main(episodes, wait_hours):
    assert episodes and len(episodes) == len(set(episodes))
    progress = HERE / 'local/voice-audit-progress.json'
    state = dict(requestedEpisodes=episodes, completed=[], failures=[], status='running', humanListened=False)
    deadline = time.monotonic() + wait_hours * 3600
    recognizer = []
    for episode in episodes:
        state.update(activeEpisode=episode, updatedUtc=datetime.now(timezone.utc).isoformat())
        save(progress, state)
        while not ready(episode):
            if time.monotonic() >= deadline:
                state.update(status='waiting-for-current-narration-time-limit'); save(progress, state)
                return
            time.sleep(10)
        try:
            report = inspect(episode, recognizer)
            state['completed'].append(dict(episode=episode, voiceSha256=report['voiceSha256'],
                durationSeconds=report['durationSeconds'],
                differingScenes=[r['scene'] for r in report['scenes'] if r['differences']],
                timestampReviewScenes=[r['scene'] for r in report['scenes'] if r['invalidTimestamps']],
                activeMedianRangeDbfs=report['activeMedianRangeDbfs']))
        except Exception:
            failure = traceback.format_exc(); print(failure, flush=True)
            state['failures'].append(dict(episode=episode, error=failure))
        save(progress, state)
    state.update(status='technical-screen-complete-editorial-review-pending', activeEpisode=None)
    save(progress, state)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('episodes', nargs='+', choices=EPISODES)
    parser.add_argument('--wait-hours', type=float, default=6)
    args = parser.parse_args()
    main(args.episodes, args.wait_hours)
