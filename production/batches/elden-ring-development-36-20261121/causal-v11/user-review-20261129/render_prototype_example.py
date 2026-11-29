"""Insert the requested Nintendo prototype example without recapturing unchanged Unity."""
import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import sys
import wave

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import render_reference as r
from prepare_reference_edit import read, save, sha, pin, norm


def prepare():
    lock_path = HERE / '06-lock-with-prototype-v1.json'
    lock = read(lock_path)
    source_path = HERE / '06-nintendo-prototype-source-v1.json'
    source = read(source_path)
    baseline_path = HERE.parent / 'edit-06-reference.json'
    baseline = read(baseline_path)
    prior = r.legacy.WORK / 'render-reference/06/80435e0740c5'
    old_proof = prior / 'render-proof.json'
    root = r.legacy.WORK / 'voice/06' / sha(lock_path)[:12]
    generation = root / 'voice-generation-v2.json'
    assert read(generation)['identity']['planSha256'] == sha(lock_path)
    q_path = root / 'voice-qa-source/06-2.json'
    q = read(q_path)
    wav = root / 'approved-voice/06-2.wav'
    assert q['sha256'] == sha(wav) and q['expected'] == lock['narrationKo'][2]
    assert norm(q['recognized']) == norm(q['expected'])
    words = q['timestamped']
    assert all(w['end'] > w['start'] for w in words)
    with wave.open(str(wav), 'rb') as f:
        count = math.ceil((f.getnframes() / f.getframerate() + .38) * 60)
    insertion = sum(baseline['voiceFrames'][:2])
    new_cues = []
    first = 0
    for last in [3, 7, 11, 15, 20, 24, 27, 32]:
        text = ' '.join(w['text'].strip() for w in words[first:last + 1])
        new_cues.append(dict(text=text,
            startFrame=insertion + round((.13 + words[first]['start']) * 60),
            endFrame=insertion + round((.13 + words[last]['end']) * 60),
            firstWord=first, lastWord=last))
        first = last + 1
    assert norm(' '.join(c['text'] for c in new_cues)) == norm(lock['narrationKo'][2])
    paragraphs = deepcopy(baseline['paragraphs'])
    for p in paragraphs[2:]:
        p['take'] += 1
        for c in p['cues']:
            c['startFrame'] += count
            c['endFrame'] += count
    paragraphs.insert(2, dict(episode='06', take=2, cues=new_cues, asrSpellingReview=[]))
    # The change of example lands in the actual pause before the first fire sentence.
    split = round((.13 + words[8]['start']) * 60)
    ranges = [(260.0, split), (307.3 - (count - split) / 60, count - split)]
    assert ranges[0][0] + split / 60 <= 269 and 289 <= ranges[1][0] < 307.3
    cuts = deepcopy(baseline['cuts'])
    for c in cuts[2:]:
        c['startFrame'] += count
        c['endFrame'] += count
    example_cuts = []
    cursor = insertion
    for i, (start, frames) in enumerate(ranges):
        example_cuts.append(dict(id=f'06-nintendo-prototype-{i}', startFrame=cursor,
            endFrame=cursor + frames, frames=frames, kind='developer-example',
            role='concrete-prototype-comparison', label='젤다 야생의 숨결 · 실제 2D 프로토타입',
            path=source['video']['path'], sha256=source['video']['sha256'],
            sourceStart=start, sourceEnd=start + frames / 60,
            classification='Nintendo original developer prototype; not Elden Ring footage'))
        cursor += frames
    cuts[2:2] = example_cuts
    pins = [pin(Path(__file__)), pin(lock_path), pin(source_path), pin(baseline_path),
            pin(old_proof), pin(generation), pin(root / 'reuse-remapped-proof.json')]
    for i in range(5):
        pins.extend([pin(root / 'approved-voice' / f'06-{i}.wav'),
                     pin(root / 'voice-qa-source' / f'06-{i}.json')])
    plan = dict(version='v11-requested-prototype-example', episode='06', lock=str(lock_path),
        voiceOutput=str(root), voiceFrames=baseline['voiceFrames'][:2] + [count] + baseline['voiceFrames'][2:],
        paragraphs=paragraphs, cuts=cuts, phases=baseline['phases'],
        bodyFrames=baseline['bodyFrames'], additionalExampleFrames=count, totalFrames=baseline['bodyFrames'] + count,
        ratio=baseline['ratio'], compactBodyTitle=baseline['compactBodyTitle'], inputs=pins,
        nativeRecaptureRequired=False, previousCutVideosReused=True,
        ratioScope='Original Elden Ring/Unity body retained 50:50. Separately requested Nintendo developer example counted separately.',
        humanReview='pending')
    path = HERE / '06-edit-with-prototype-v1.json'
    if path.exists():
        assert read(path) == plan
    else:
        save(path, plan)
    return path, plan, prior


def run(execute=False):
    plan_path, plan, prior = prepare()
    for p in plan['inputs']:
        assert sha(Path(p['path'])) == p['sha256']
    old = read(prior / 'render-proof.json')
    for row in old['cuts']:
        assert sha(Path(row['path'])) == row['sha256']
    inputs = [plan_path, Path(__file__), Path(r.__file__), Path(r.legacy.__file__),
              Path(r.float_narration.__file__), r.film.FORMAT, r.music.PLAN_FILE,
              Path(r.music.__file__), Path(r.film.__file__)]
    identity = {str(p): sha(p) for p in inputs}
    fp = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    out = r.legacy.WORK / 'user-corrections/06' / fp[:12]
    print(json.dumps(dict(output=str(out), fingerprint=fp, newExampleSeconds=plan['additionalExampleFrames'] / 60)), flush=True)
    if not execute:
        return out
    if (out / 'render-proof.json').exists():
        proof = read(out / 'render-proof.json')
        for f in ('clean', 'captioned'):
            assert sha(out / proof[f]['path']) == proof[f]['sha256']
        print('Exact finished prototype edit preserved.', flush=True)
        return out
    out.mkdir(parents=True, exist_ok=True)
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    with r.legacy.reservation(out):
        painter = r.film.compositor(read(r.film.FORMAT), '06')
        # Validate all actual caption clauses before encoding.
        from PIL import Image
        for p in plan['paragraphs']:
            for cue in p['cues']:
                painter.captioned(Image.new('RGBA', (1080, 1920)), cue['text'])
        rows = []
        original = {row['storyBeat']['id']: row for row in old['cuts']}
        for i, cut in enumerate(plan['cuts']):
            if cut['kind'] != 'developer-example':
                row = deepcopy(original[cut['id']])
            else:
                assert sha(Path(cut['path'])) == cut['sha256']
                row = r.legacy.compose_cut(r.BeatPainter(painter, plan['compactBodyTitle']), i,
                    cut['frames'], Path(cut['path']), cut['sourceStart'],
                    dict(seconds=[0], labels=[cut['label']]), out, False)
                row['developerExample'] = True
                print(f'06: original prototype excerpt {i} composed', flush=True)
            row['storyBeat'] = cut
            rows.append(row)
        root = Path(plan['voiceOutput'])
        takes = []
        for i in range(5):
            path = root / 'approved-voice' / f'06-{i}.wav'
            qp = root / 'voice-qa-source' / f'06-{i}.json'
            takes.append(dict(path=path, proof=qp, review=read(qp), **r.pcm(path)))
        narration = r.float_narration.narration_audio(takes, plan['voiceFrames'], out)
        frames = plan['totalFrames']
        assert sum(row['frames'] for row in rows) == sum(plan['voiceFrames']) == frames
        track = read(r.music.PLAN_FILE)['music'][1]
        sound, mix = r.music.mixed_sound('06', track, [row['frames'] for row in rows], out, voice=narration)
        listing = out / 'visual.ffconcat'
        listing.write_text(''.join(f"file '{Path(row['path']).as_posix()}'\n" for row in rows), 'utf8')
        clean = out / 'clean.mp4'
        r.edit.ffmpeg('-f', 'concat', '-safe', 0, '-i', listing, '-i', sound,
            '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-movflags', '+faststart', clean)
        clean_info = r.edit.validate(clean, frames)
        captions, cues = r.film.caption_track('06', painter, plan['paragraphs'], frames, out)
        captioned = out / 'captioned.mp4'
        r.edit.ffmpeg('-threads', 2, '-i', clean, '-f', 'concat', '-safe', 0, '-i', captions,
            '-filter_complex_threads', 2, '-filter_complex', '[0:v][1:v]overlay=0:1470:eof_action=pass:shortest=1[out]',
            '-map', '[out]', '-map', '0:a:0', '-c:v', 'libx264', '-threads', 4,
            '-preset', 'ultrafast', '-crf', 19, '-c:a', 'copy', '-frames:v', frames,
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', captioned)
        caption_info = r.edit.validate(captioned, frames)
        lock = read(Path(plan['lock']))
        subtitles = []
        for i, p in enumerate(plan['paragraphs']):
            subtitles.append(f"{i+1}\n{r.edit.code_time(p['cues'][0]['startFrame'])} --> {r.edit.code_time(p['cues'][-1]['endFrame'])}\n{lock['narrationEn'][i]}\n")
        (out / 'en.srt').write_text('\n'.join(subtitles), 'utf8')
        save(out / 'render-proof.json', dict(version=plan['version'], episode='06', fingerprint=fp,
            sourceInputs=identity, clean=clean_info, captioned=caption_info, cuts=rows,
            voiceFrames=plan['voiceFrames'], voiceLockSha256=sha(Path(plan['lock'])), mix=mix, music=track,
            captionPixelReview=r.film.caption_pixels(captioned, cues, out),
            subtitles={l:sha(out / f'{l}.srt') for l in ('ko', 'en')}, approvedVoice=True,
            actualGameplayBodyFrames=plan['ratio']['actualGameplay'], nativeUnityFrames=plan['ratio']['unity'],
            additionalDeveloperExampleFrames=plan['additionalExampleFrames'], requestedCombatAppendixFrames=0,
            originalUnityCutsReused=2, originalVoiceTakesByteExact=4,
            finalMixAsr='pending', localLevelContextReview='pending', movingVisualReview='pending',
            actualHumanListening=False, finalEpisodeComplete=False))
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--execute', action='store_true')
    run(p.parse_args().execute)
