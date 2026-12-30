"""Local 115/116 editions. mix() requires an existing guarded mix-<n> reservation."""
from itertools import groupby
import json
import math
import os
import re
import shutil
import wave

import soundfile as sf

from catalog_edit import M, audio_hash, ff, measure, mix_filters, once
from clock130 import RATE, digest, frame, require
from revised_game import PINS
from series import A, D, P, Q, R, W, guard, prev, read, sha, v3

MUSIC = '06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'
LIBRARY = R/'shared/assets/music/youtube-audio-library'
LICENSE = 'd6f4eb85b9648a41cd9f3cb623002ea26c6df73f9cc7fbd6bf92e80d6750d355'
CREDIT = 'Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'
CREDITS = {
    'ko': '배경음악　13초부터 일부 발췌, 음량 조절, 발화 중 감쇠 및 시작과 끝 페이드\n'+CREDIT,
    'en': 'Music　Excerpt starting 13 seconds into the track, with level adjustment, narration ducking and fades\n'+CREDIT,
}
TOOLS = {
    'catalog_edit.py': '443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'edit103.py': 'dae08be6398c13b7d983d5994415991ffb285aeeaebd0130dd7f6ab37720ac90',
    'clock130.py': 'ea1a86503790ca7f67fa886678e5566c013772b084f09e76631036ba5ccc4058',
}


def check_credits(doc):
    require(doc['music'] == MUSIC, 'Wrong music record')
    for lang, suffix in CREDITS.items():
        desc = doc[lang]['description']
        require(desc.endswith('\n\n'+suffix) and desc.count(CREDIT) == 1, 'Check final credit '+lang)


def _policy():
    previous = P/'trials/130-copy-v1.json'
    require(__debug__ and all(sha(P/k) == v for k, v in TOOLS.items())
            and M == LIBRARY/'Nimbus-Eveningland.mp3'
            and M.resolve() == R.resolve()/M.relative_to(R)
            and sha(LIBRARY/'Nimbus-Eveningland.LICENSE.md') == LICENSE
            and read(prev/'levels-01.json')['music'] == MUSIC
            and sha(previous) == '19878db0caae105041a258b9442c6bf2162b34248540abcf74e9b744928ac864',
            'Check approved sound sources')
    doc = read(previous)
    check_credits(doc)
    require(all(sha(v3/'output/01'/f'description.{lang}.txt') == doc['template'][lang]
                for lang in CREDITS), 'Check v3 credits')


def check_voice(job, pcm):
    """Keep the native PCM. A frame ceiling only controls pictures, never narration."""
    n, samples, gate = job['n'], job['samples48'], job['gate']
    require(type(n) is int and n in PINS and n == gate['n']
            and job['plan'] == gate['plan'] == PINS[n] and gate['voice'] == job['voice']
            and gate['audit'] == job['audit'] and gate['listened'] is True
            and gate['acceptedRaw'] is True and gate['holds'] == []
            and job['sourceAudio'] is job['humanApproved'] is False and job['localReviewOnly'] is True
            and job['paddingSamples'] == 0, 'Reviewed original voice required')
    source = (P/f'plans/{n}.json').read_bytes()
    require(digest(source) == PINS[n], 'Plan changed')
    lines = json.loads(source)['lines']
    ids = [line['id'] for line in lines]
    require(gate['reviewed'] == ids == [c['id'] for c in job['cues']]
            and job['rate'] == RATE and type(samples) is int and samples > 0 and len(pcm) == 2*samples
            and digest(pcm) == job['pcmSha'] and job['fps'] == 60 and job['frames'] == frame(samples),
            'Voice clock or cue coverage changed')
    pos, items = 0, []
    groups = groupby(lines, key=lambda line: line['shot'])
    for i, ((name, block), shot) in enumerate(zip(groups, job['shots'], strict=True), 1):
        ident = f's{i:02}'
        end = shot['end48']
        expected = [line['id'] for line in block]
        require(shot['id'] == ident and shot['shot'] == name and shot['cues'] == expected
                and type(end) is int and end%2 == 0 and pos == shot['start48'] < end <= samples
                and shot['start'] == frame(pos) and shot['count'] == frame(end)-frame(pos)
                and re.fullmatch('[a-f0-9]{64}', shot['sha256']), 'Clipped, moved or substituted take')
        at = pos
        for k in expected:
            cue = job['cues'][k-1]
            require(cue['take'] == ident and cue['shot'] == name
                    and at <= cue['start48'] < cue['end48'] <= end
                    and cue.get('sourceAudio', False) is False, 'Spoken interval or game audio changed')
            at = cue['end48']
        items.append(dict(id=ident, source=shot['sha256'], start48=pos, end48=end, pcm=digest(pcm[2*pos:2*end])))
        pos = end
    require(pos == samples, 'Incorrect narration endpoint')
    return items


def pilot_ranges(job):
    """Comparison points for listening at a fixed volume. Units are native mono samples."""
    samples = job['samples48']
    middle = next(s for s in job['shots'] if s['shot'] == 'G2')
    if samples <= 60*RATE:
        spans = [[0, samples]]
    else:
        width = 15*RATE
        center = (middle['start48']+middle['end48'])//2
        start = max(width, min(center-width//2, samples-2*width))
        spans = [[0, width], [start, start+width], [samples-width, samples]]
    joins = [s['start48'] for s in job['shots'][1:] if any(a <= s['start48'] < b for a,b in spans)]
    return dict(ranges48=spans, joins48=joins, sourceAudio=False, plannedOnly=True)


def _edition(folder, qa, job):
    n = str(job['n'])
    require(re.fullmatch('[a-f0-9]{20}', folder.name), 'Wrong local edition')
    for p, wanted in [(folder, A/n/folder.name), (qa, Q/n/('edition-'+folder.name))]:
        canonical = D.resolve()/wanted.relative_to(D)
        require(p in (wanted, canonical) and p.resolve() == canonical, 'Wrong edition path')
    for root, names in [(folder, ('voice.wav', 'mix.wav', 'master.m4a')),
                        (qa, ('inputs.json', 'timeline.json', 'listening.json', 'levels.json'))]:
        require(all((root/name).resolve() == root.resolve()/name for name in names), 'Linked audio or metadata')
    pin = sha(qa/'inputs.json')
    meta = read(qa/'inputs.json')
    require(pin[:20] == folder.name and all(meta[k] == job[k] for k in ('n', 'plan', 'voice', 'audit'))
            and meta['pcm'] == job['pcmSha'] and meta['frameCount'] == job['frames']
            and meta['music'] == MUSIC and meta['localReviewOnly'] is True and meta['humanApproved'] is False
            and sha(qa/'timeline.json') == meta['clock'] and read(qa/'timeline.json') == job
            and read(qa/'listening.json') == job['gate'],
            'Edition inputs or listening changed')
    return pin


def _track(path, count):
    i = sf.info(path)
    require((i.frames, i.channels, i.samplerate, i.subtype) == (count, 2, RATE, 'FLOAT'),
            'Unexpected master length or format')


def _levels(levels):
    final = levels['final']
    require(math.isfinite(float(final['input_i'])) and math.isfinite(float(final['input_tp']))
            and float(final['input_tp']) <= -1.5 and levels['correction'] <= 0
            and levels['gainDb'] == -16-float(levels['narration']['input_i'])
            and levels['musicGainDb'] == -32-float(levels['background']['input_i'])
            and levels['musicStart'] == 13 and levels['fadeIn'] == .18 and levels['fadeOut'] == .75
            and levels['voicePadding'] == 0 and levels['voiceStretch'] is False
            and levels['musicDucked'] is levels['localReviewOnly'] is True and levels['sourceAudio'] is False
            and levels['musicCredits'] == CREDITS and levels['musicLicense'] == LICENSE
            and re.fullmatch('SHA256=[0-9a-fA-F]{64}', levels['masterPackets']), 'Recheck mix or true peak')


def verify(folder, qa, job, pcm):
    items = check_voice(job, pcm)
    _policy()
    gate = _edition(folder, qa, job)
    levels = read(qa/'levels.json')
    raw, track, master = (folder/name for name in ('voice.wav', 'mix.wav', 'master.m4a'))
    require(levels['gate'] == gate and levels['plan'] == job['plan'] and levels['frames'] == job['samples48']
            and levels['rate'] == RATE and levels['items'] == items and levels['pcm'] == job['pcmSha']
            and levels['pilot'] == pilot_ranges(job) and levels['music'] == sha(M) == MUSIC
            and levels['voice'] == sha(raw) and levels['mix'] == sha(track) and levels['aac'] == sha(master),
            'Changed edition or recorded audio')
    _levels(levels)
    with wave.open(str(raw)) as f:
        require(f.getparams()[:5] == (1, 2, RATE, job['samples48'], 'NONE')
                and f.readframes(f.getnframes()) == pcm, 'Modified narration')
    _track(track, job['samples48'])
    return levels


def mix(folder, qa, job, pcm):
    """Only the caller reserves resources. A partial edition is never overwritten."""
    items = check_voice(job, pcm)
    gate = _edition(folder, qa, job)
    _policy()
    g = guard()
    lease = read(g.LEASE)
    def owned():
        require(lease['phase'] == f"mix-{job['n']}" and read(g.LEASE) == lease
                and all(g.ours(r) and r['pid'] == os.getpid() and g.alive(r)
                        for r in (lease, read(W/'worker.json')))
                and not any(p != W/'worker.json' for p in W.glob('*worker.json'))
                and not any(W.glob('*-wait.json')) and not (W/'remaining98.stop').exists()
                and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(), 'Lost local mix owner')
    owned()
    if (qa/'levels.json').exists():
        return verify(folder, qa, job, pcm)
    require(not folder.exists() and sha(M) == MUSIC, 'Prior audio or changed library track')
    samples = job['samples48']
    folder.mkdir()
    raw, track, master = (folder/name for name in ('voice.wav', 'mix.wav', 'master.m4a'))
    with raw.open('xb') as dst, wave.open(dst, 'wb') as f:
        f.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        f.writeframes(pcm)
    voice = measure(raw)
    bg = measure(M, music_samples=samples)
    gain, bed = -16-float(voice['input_i']), -32-float(bg['input_i'])
    owned()
    ff('-i', raw, '-stream_loop', '-1', '-ss', '13', '-i', M, '-filter_complex', mix_filters(samples, gain, bed),
       '-map', '[mix]', '-c:a', 'pcm_f32le', track)
    _track(track, samples)
    correction = 0.
    for i in range(3):
        owned()
        attempt = folder/f'test-{i}.m4a'
        ff('-i', track, '-af', f'volume={correction}dB', '-c:a', 'aac', '-b:a', '256k', attempt)
        final = measure(attempt)
        if float(final['input_tp']) <= -1.5:
            break
        correction += -1.85-float(final['input_tp'])
    else:
        raise ValueError('AAC true peak')
    owned()
    with attempt.open('rb') as src, master.open('xb') as dst:
        shutil.copyfileobj(src, dst)
    require(sha(master) == sha(attempt) and _edition(folder, qa, job) == gate and sha(M) == MUSIC,
            'Changed master, source or inputs')
    levels = dict(plan=job['plan'], gate=gate, items=items, voice=sha(raw), pcm=job['pcmSha'],
                  music=MUSIC, musicLicense=LICENSE, musicCredits=CREDITS, background=bg,
                  gainDb=gain, musicGainDb=bed, narration=voice, frames=samples, rate=RATE,
                  correction=correction, final=final, mix=sha(track), aac=sha(master),
                  masterPackets=audio_hash(master), musicStart=13, fadeIn=.18, fadeOut=.75,
                  musicDucked=True, voicePadding=0, voiceStretch=False, sourceAudio=False,
                  localReviewOnly=True, pilot=pilot_ranges(job))
    _levels(levels)
    owned()
    once(qa/'levels.json', levels)
    return verify(folder, qa, job, pcm)
