"""Final AAC check for TABS #119. Only run(assembly, decoded_sha, start=True) can launch.

Use all 18 original recordings without replacements or changes of speed.
Compare 67 spoken cues after independent recognition and meter 17 physical joins.
The result remains local and requires a separate listening pass.
"""
import os
from pathlib import Path
import re
import subprocess

import numpy as np

import mixed130 as base
import revised_mixed as prior
import sound119 as sound
import voice119 as voice
import readback119 as original
from heard130 import encode
from clock130 import digest, frame, require
from game119 import PLAN
from mixed130 import blind, canonical, decode, mix103, recognition, wav
from revised_mixed import fresh, ownership
from series import A, P, Q, R, W, approved, read, sha
from voice130 import for_asr, save

SOURCE = {
    **prior.SOURCE, **sound.TOOLS,
    'revised_mixed.py':'1ff8b1927aa7572c1fa3329701f5052119dff55e1c997ca169e2a1fd1e2fc5de',
    'sound119.py':'6ba8e9e7368d77101eb1de41eb0efb4c0f61592218fde678d482c22bcb7e8ccd',
}
# These sources are locked by the actual edition. No borrowing a completed voice or timeline.
PROGRAMS = ('assembly119.py','voice_cut119.py',sound.RECEIPT,'revision_clock.py')


def lesson(job):
    require(type(job['n']) is int and job['n'] == 119 and job['plan'] == PLAN == voice.PINS[119][0] == sound.PLAN
            and voice.LOCKS[119] == ('bind119', 67, 18), 'Wrong TABS lesson')


def paths(bundle):
    """Normalize only the catalog junction. Keep the existing ASR manifest on D: paths."""
    pin, _, job, _, _, qa, media, dest = bundle
    n, key = job['n'], pin[:20]
    lesson(job)
    require(re.fullmatch('[0-9a-f]{64}', pin), 'Wrong local edition')
    expected = Q/str(n)/('edition-'+key), W/(f'edition{n}-'+key), A/str(n)/key
    for p, wanted in zip((qa, dest, media), expected, strict=True):
        require(p in (wanted, canonical(wanted).resolve()) and p.resolve() == wanted.resolve(), 'Wrong edition path')
    root = canonical(expected[0]/'mix-readback')
    manifest = canonical(P/'voice-settings'/f'{n}-final-{key}.json')
    return *expected, root, manifest


def selection(qa, job):
    """Bind the exact listened raw assembly without passing its word edits into recognition."""
    lesson(job)
    gate = job['gate']
    chosen, audit = (read(canonical(qa/k)) for k in ('selected.json', 'audit.json'))
    # This requires the actual voice_cut119.PIN, one local native book and all 18 takes.
    book, note = sound._takes(gate)
    origins = {f's{i:02}':note['voice'] for i in range(1,19)}
    require(digest(encode(chosen)) == job['voice'] == gate['voice']
            and digest(encode(audit)) == job['audit'] == gate['audit']
            and chosen['items'] == list(book.values())
            and job['pcmSha'] == note['pcmSha'] and job['samples48'] == note['samples48']
            and chosen['n'] == audit['n'] == gate['n'] == 119
            and len(job['shots']) == len(chosen['items']) == len(audit['items']) == 18
            and audit['plan'] == gate['plan'] == PLAN and chosen['origins'] == origins
            and gate['listened'] is gate['acceptedRaw'] is True and gate['humanApproved'] is False
            and gate['holds'] == [] and audit['mapped'] == gate['reviewed'] == list(range(1,68))
            and audit['listen'] == gate['listen'] == sha(canonical(P/sound.RECEIPT))
            and audit['joins']==note['joins'] and audit['wordChanges']==note['heard']
            and read(canonical(qa/'listening.json')) == gate, 'Changed selection or listening proof')
    for key, s, v, r in zip(origins, job['shots'], chosen['items'], audit['items'], strict=True):
        require(key == s['id'] == r['id'] == v['id'] and s['shot'] == v['shot'] == r['shot']
                and s['file'] == v['file'] == f'native/{key}.wav'
                and v['sha256'] == s['sha256'] and v['samples'] == s['end48']-s['start48'] == r['samples48']
                and r['blindAsrSha']==note['firstSourceSHA'][key]
                and sha(canonical(qa/(key+'-words.json'))) == r['asrSha'], 'Changed take or word record')


def spans(job):
    n = job['n']
    lesson(job)
    _, lines, count = voice.LOCKS[n]
    ids = list(range(1, lines+1))
    require([c['id'] for c in job['cues']] == ids and len(job['shots']) == count
            and job['fps']==60 and job['rate']==48000 and job['paddingSamples']==0
            and job['sourceAudio'] is job['humanApproved'] is False and job['localReviewOnly'] is True,
            'Incomplete or modified lesson')
    out, at = [], 0
    for i, shot in enumerate(job['shots'], 1):
        ident = f's{i:02}'
        end = shot['end48']
        cues = [c for c in job['cues'] if c['take'] == ident]
        require(shot['id'] == ident and type(end) is int and shot['start48'] == at < end and end%2 == 0
                and shot['start'] == frame(at) and shot['count'] == frame(end)-frame(at)
                and cues and [c['id'] for c in cues] == shot['cues']
                and all(a['end48']<=b['start48'] for a,b in zip(cues,cues[1:]))
                and all(c['shot'] == shot['shot'] and at <= c['start48'] < c['end48'] <= end for c in cues),
                'Unexpected scene or shifted voice')
        out.append(dict(id=i, scene=f'm{i:03}', take=ident, shot=shot['shot'], cues=shot['cues'],
                        frames=[frame(at), frame(end)], startSample=at//2, endSample=end//2, samples=(end-at)//2))
        at = end
    require(at == job['samples48'] and frame(at) == job['frames']
            and [i for r in out for i in r['cues']] == ids, 'Wrong voice coverage')
    return out


def measure(job, pcm, data):
    speech, mixed = [np.frombuffer(raw, '<i2').astype('float64')/32768 for raw in (for_asr(pcm), data)]
    require(len(speech) == len(mixed) == job['samples48']//2, 'Wrong decoded duration')
    rows = spans(job)
    corr = base.compare_speech(mixed, speech, rows)
    readings, review, joins = [], [], []
    for r in rows:
        i, a, b = r['id'], r['startSample'], r['endSample']
        r.update(mix103.levels(speech, mixed, a, b))
        values, low = base.windows(i, speech[a:b], speech, mixed, a)
        _, mixed_low = base.windows(i, mixed[a:b], mixed, mixed, a)
        readings.append(dict(take=r['take'], windows=values))
        review.extend(dict(layer=layer, take=r['take'], start=x, stop=y)
                      for layer, items in [('voice', low), ('mix', mixed_low)] for _,x,y in items)
        if i > 1:
            prior = rows[i-2]
            db = round(r['activeDb']-prior['activeDb'], 3)
            joins.append(dict(before=prior['take'], after=r['take'], cue=r['cues'][0],
                              sample48=a*2, sec=a/blind.RATE, db=db, flag=abs(db) >= 3))
    return rows, dict(rawTimeBase=blind.RATE, frameMs=400, hopMs=100, readings=readings,
                      review=review, joins=joins, downmix=corr)


def report(root, job, meta, monitor, records, stats):
    lesson(job)
    info = read(canonical(root/'mix.asr-review.json'))
    n = job['n']
    _, lines, count = voice.LOCKS[n]
    require(info['complete'] is True and info['sceneCount'] == len(records) == count
            and [r['take'] for r in records] == [f's{i:02}' for i in range(1, count+1)]
            and [(j['before'], j['after']) for j in stats['joins']] ==
                [(a['take'], b['take']) for a,b in zip(records, records[1:])], 'Incomplete mix readback')
    files = {name:sha(canonical(root/name)) for name in
             ('input.json', 'job.json', 'mix.asr-review.json', 'mix.asr-review.txt')}
    full = []
    for r, summary in zip(records, info['scenes'], strict=True):
        path = canonical(root/'asr'/(r['scene']+'.json'))
        files[path.relative_to(root).as_posix()] = sha(path)
        full.append(recognition(job, r, summary, read(path)))
    pending = {r['take'] for r in full if r['holds']} | {v['take'] for v in stats['review']}
    for join in stats['joins']:
        if join['flag']:
            pending.update([join['before'], join['after']])
    mapped = [c['id'] for r in full for c in r['matches']]
    review = [i for r in full if r['take'] in pending for i in r['cues']]
    return dict(n=n, monitor=monitor, frames=job['frames'], samples48=job['samples48'],
                plan=job['plan'], voice=job['voice'], voiceAudit=job['audit'], decoded=meta['decoded'],
                files=files, records=full, manifest=meta['manifest'], runner=meta['runner'], model=meta['model'],
                mapped=mapped, allBoundaries=mapped == list(range(1, lines+1)), listenAgain=review,
                levels=stats, automatic=True, humanListening=False, humanApproved=False,
                localReviewOnly=True, accepted=False)


def identity(proof, job, encoded, edition):
    lesson(job)
    require(proof['n'] == 119 and proof['plan'] == PLAN
            and proof['frames'] == job['frames'] and proof['samples48'] == job['samples48']
            and proof['inputs'] == edition and proof['encoded'] == encoded
            and proof['localReviewOnly'] is True and proof['humanApproved'] is False
            and proof['publicUseConfirmed'] is False and proof['registered'] is False
            and {'captioned.mp4', 'clean.mp4'} <= proof['files'].keys(), 'Wrong decoded pair')


def inputs(a, bundle, pin, files):
    edition, meta, job = bundle[:3]
    qa, dest, media, _, _ = files
    lesson(job)
    require(a.n==119 and files==paths(bundle) and digest(encode(meta))==edition
            and meta['clock']==digest(encode(job)) and meta['n']==119 and meta['plan']==PLAN
            and meta['pcm']==job['pcmSha'] and meta['frameCount']==job['frames']
            and meta['localReviewOnly'] is True and meta['humanApproved'] is False
            and set(PROGRAMS)<=meta['programs'].keys(), 'Expected the current TABS edition')
    original.sources()
    sources = dict(SOURCE, **{k:meta['programs'][k] for k in PROGRAMS})
    require(__debug__ and sha(blind.RUNNER) == mix103.RUNNER_SHA
            and all(sources[k] == meta['programs'][k] for k in sources.keys() & meta['programs'].keys())
            and all(sha(canonical(P/name)) == value for name,value in sources.items())
            and (blind.speech.model/'model.safetensors').is_file(), 'Review tools changed')
    a.verify(bundle)
    selection(qa, job)
    require(sha(canonical(qa/'inputs.json')) == edition and read(qa/'inputs.json') == meta
            and sha(canonical(qa/'subtitles.json')) == meta['subtitles']
            and sha(canonical(qa/'decoded.json')) == pin, 'Edition or decoded receipt changed')
    proof = read(qa/'decoded.json')
    identity(proof, job, sha(canonical(qa/'encoded.json')), edition)
    for name, value in proof['files'].items():
        require(Path(name).name == name and sha(canonical(dest/name)) == value, 'Changed decoded input')
    levels = read(canonical(qa/'levels.json'))
    packets = levels['masterPackets']
    require(re.fullmatch('SHA256=[a-fA-F0-9]{64}', packets)
            and all(sound.audio_hash(f) == packets for f in
                    (media/'master.m4a', dest/'captioned.mp4', dest/'clean.mp4')), 'Paired AAC differs')
    return dict(n=job['n'], decoded=pin, encoded=proof['encoded'], plan=job['plan'], voice=job['voice'],
                audit=job['audit'], frames=job['frames'], samples48=job['samples48'], pcmSha=job['pcmSha'],
                files=proof['files'], audio=proof['audio'], aac=levels['aac'], packets=packets, inputs=edition,
                levelsSha=sha(qa/'levels.json'), runner=sha(blind.RUNNER), python=sha(blind.PYTHON),
                model=str(blind.speech.model), driver=sha(Path(__file__)), sources=sources)


def process(a, bundle, pin, files, token=None):
    qa, dest, _, root, manifest = files
    create = token is not None
    job, pcm = bundle[2], bundle[4]
    if create:
        ownership(a,token)
        fresh(qa,root,manifest)
    pins = inputs(a, bundle, pin, files)
    data, count = decode(dest/'captioned.mp4', job['samples48'])
    require(pins['audio'] == dict(samples48=job['samples48'], decodedSamples48=count, mono24=digest(data)),
            'Different decoded speech clock')
    records, stats = measure(job, pcm, data)
    script, cfg = mix103.blind(root, range(1, len(records)+1))
    source, wavfile = canonical(qa/'listening-source.json'), canonical(qa/'listen-24k.wav')
    if create:
        ownership(a, token)
        fresh(qa, root, manifest)
        root.mkdir()
        (root/'chunks').mkdir()
        save(root/'input.json', script)
        save(manifest, cfg)
    monitor = dict(aac=pins['aac'], file=pins['files']['captioned.mp4'], decoded=pin,
                   pcm=wav(wavfile, data, create), pcmBytes=digest(data), source=pins['driver'],
                   decodedSamples48=count, samples48=job['samples48'], rate=blind.RATE)
    for r in records:
        chunk = data[2*r['startSample']:2*r['endSample']]
        r['audio'] = wav(root/'chunks'/(r['scene']+'-scene.wav'), chunk, create)
    meta = dict(pins, manifest=sha(manifest), script=sha(canonical(root/'input.json')), monitor=monitor,
                chunks={r['scene']:r['audio'] for r in records})
    jobfile = canonical(root/'job.json')
    if create:
        save(source, monitor)
        save(jobfile, meta)

    def check():
        require(read(manifest) == cfg and read(root/'input.json') == script and read(source) == monitor
                and read(jobfile) == meta and sha(manifest) == meta['manifest']
                and sha(root/'input.json') == meta['script'] and sha(wavfile) == monitor['pcm']
                and all(sha(canonical(root/'chunks'/(k+'-scene.wav'))) == v for k,v in meta['chunks'].items()),
                'Changed monitor or blind inputs')

    check()
    if create:
        require(not (root/'asr').exists() and not any(root.glob('mix.asr-*'))
                and not (root/'audit.json').exists() and sha(qa/'decoded.json') == pin, 'Prior job or changed pair')
        ownership(a, token)
        subprocess.run([blind.PYTHON, '-B', '-u', '-X', 'utf8', blind.RUNNER, '--project', P.name,
                        '--manifest', manifest.relative_to(R), '--device', 'cuda', '--model', blind.speech.model],
                       cwd=R, env=dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1'),
                       creationflags=subprocess.CREATE_NO_WINDOW, check=True)
        ownership(a, token)
        require(inputs(a, a.inputs(), pin, files) == pins, 'Changed edition during ASR')
        check()
    out = report(root, job, meta, monitor, records, stats)
    target = canonical(root/'audit.json')
    if create:
        save(target, out)
    require(read(target) == out, 'Changed mixed audit')
    return out


def run(a, pin, start=False):
    """Use decoded.json SHA-256. Recheck completed output without repeating recognition."""
    require(type(a.n) is int and a.n==119 and re.fullmatch('[a-f0-9]{64}',pin),'Expected #119 and decoded SHA-256')
    bundle = a.inputs()
    files = paths(bundle)
    qa, _, _, root, manifest = files
    require(sha(canonical(qa/'decoded.json')) == pin, 'Expected exact decoded.json SHA-256')
    if canonical(root/'audit.json').is_file():
        return process(a, bundle, pin, files)
    require(start is True, 'No complete mixed audit')
    fresh(qa, root, manifest)
    voice.scope(119)
    require(approved.headroom()[0] >= 9216, 'ASR needs 9 GiB')
    with a.resource('asr'):
        token = a.owned('asr')[1]['token']
        ownership(a, token)
        fresh(qa, root, manifest)
        return process(a, bundle, pin, files, token)
