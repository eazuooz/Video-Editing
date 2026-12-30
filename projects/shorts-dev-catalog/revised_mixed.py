"""Post-decode independent AAC audit for 115/116. run(a,pin,start=True) is the only launch path."""
import os
from pathlib import Path
import re
import subprocess

import numpy as np

import mixed130 as base
import revised_sound as sound
import revised_voice as voice
import revision_voice_cut as cut
from clock130 import digest, frame, require
from mixed130 import blind, canonical, decode, mix103, recognition, wav
from revised_game import PINS
from series import A, P, Q, R, W, approved, read, sha
from voice130 import for_asr, save

SOURCE = {
    **{k:v for k,v in base.SOURCE.items() if k not in ('sound130.py', 'cut130.py')},
    'mixed130.py': 'f1f876d3efabb46aaa8d5b673c477cb92e24f5927999080a8e386d03132d2017',
    'revised_sound.py': '40b3e7a84bdcac18cc18c0b65284ab8ed466cd99fbb2ad9801fe624ba69204e9',
    'revised_readback.py': '459ca232a00545088671eb593c3bca93f2dba3ed83a51eb941794b628751fea0',
    'revised_voice.py': 'e75cce4acd50e54a0412b4a0f80b85f2666b41f5e0a4b6bc2eccdb65bb2b3a21',
}


def paths(bundle):
    """Normalize only the catalog junction. Keep the existing ASR manifest on D: paths."""
    pin, _, job, _, _, qa, media, dest = bundle
    n, key = job['n'], pin[:20]
    require(type(n) is int and n in PINS and job['plan'] == PINS[n] and re.fullmatch('[0-9a-f]{64}', pin),
            'Wrong local edition')
    expected = Q/str(n)/('edition-'+key), W/(f'edition{n}-'+key), A/str(n)/key
    for p, wanted in zip((qa, dest, media), expected, strict=True):
        require(p in (wanted, canonical(wanted).resolve()) and p.resolve() == wanted.resolve(), 'Wrong edition path')
    root = canonical(expected[0]/'mix-readback')
    manifest = canonical(P/'voice-settings'/f'{n}-final-{key}.json')
    return *expected, root, manifest


def fresh(qa, root, manifest):
    require(not any(p.exists() for p in (root, manifest, qa/'listen-24k.wav', qa/'listening-source.json'))
            and not any(qa.parent.glob('edition-*/mix-readback'))
            and not any(manifest.parent.glob(qa.parent.name+'-final-*.json')), 'Inspect prior blind readback')


def selection(qa, job):
    """Raw listening corrections bind the selected takes. Never apply them to the mixed recognizer."""
    n = job['n']
    _, name, pin = cut.PROOF[n]
    chosen, audit = (read(canonical(qa/k)) for k in ('selected.json', 'audit.json'))
    require(digest(cut.encode(chosen)) == job['voice'] and digest(cut.encode(audit)) == job['audit']
            and chosen['n'] == audit['n'] == n and audit['plan'] == job['plan']
            and audit['listen'] == job['gate']['listen'] == pin == sha(P/f'trials/{name}.json')
            and audit['mapped'] == job['gate']['reviewed'] and read(canonical(qa/'listening.json')) == job['gate'],
            'Different selected recordings or listening record')
    for s, v, r in zip(job['shots'], chosen['items'], audit['items'], strict=True):
        key = s['id']
        require(key == r['id'] == v['id'] and s['shot'] == v['shot'] == r['shot']
                and v['sha256'] == s['sha256'] and v['samples'] == s['end48']-s['start48'] == r['samples48']
                and sha(canonical(qa/(key+'-words.json'))) == r['asrSha'], 'Changed take or word record')


def spans(job):
    n = job['n']
    require(n in PINS and job['plan'] == PINS[n], 'Wrong lesson')
    _, lines, count = voice.LOCKS[n]
    ids = list(range(1, lines+1))
    require([c['id'] for c in job['cues']] == ids and len(job['shots']) == count, 'Incomplete lesson')
    out, at = [], 0
    for i, shot in enumerate(job['shots'], 1):
        ident = f's{i:02}'
        end = shot['end48']
        cues = [c for c in job['cues'] if c['take'] == ident]
        require(shot['id'] == ident and shot['start48'] == at < end and end%2 == 0
                and shot['start'] == frame(at) and shot['count'] == frame(end)-frame(at)
                and cues and [c['id'] for c in cues] == shot['cues']
                and all(c['shot'] == shot['shot'] and at <= c['start48'] < c['end48'] <= end for c in cues),
                'Unexpected scene or shifted voice')
        out.append(dict(id=i, scene=f'm{i:03}', take=ident, shot=shot['shot'], cues=shot['cues'],
                        frames=[frame(at), frame(end)], startSample=at//2, endSample=end//2, samples=(end-at)//2))
        at = end
    require(at == job['samples48'] and [i for r in out for i in r['cues']] == ids, 'Wrong voice coverage')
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
    info = read(canonical(root/'mix.asr-review.json'))
    n = job['n']
    _, lines, count = voice.LOCKS[n]
    require(info['complete'] is True and info['sceneCount'] == len(records) == count
            and len(stats['joins']) == count-1, 'Incomplete mix readback')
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
    n = job['n']
    require(proof['n'] == n and proof['plan'] == job['plan'] == PINS[n]
            and proof['frames'] == job['frames'] and proof['samples48'] == job['samples48']
            and proof['inputs'] == edition and proof['encoded'] == encoded
            and proof['localReviewOnly'] is True and proof['humanApproved'] is False
            and proof['publicUseConfirmed'] is False and proof['registered'] is False
            and {'captioned.mp4', 'clean.mp4'} <= proof['files'].keys(), 'Wrong decoded pair')


def inputs(a, bundle, pin, files):
    edition, meta, job = bundle[:3]
    qa, dest, media, _, _ = files
    programs = ('revision_voice_cut.py', f"pickup{job['n']}.py")
    sources = dict(SOURCE, **{k:meta['programs'][k] for k in programs})
    require(__debug__ and sha(blind.RUNNER) == mix103.RUNNER_SHA
            and all(sha(P/name) == value for name,value in sources.items())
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


def ownership(a, token):
    g, lease = a.owned('asr')
    require(lease['phase'] == 'asr' and lease['token'] == token and lease == read(g.LEASE)
            and all(g.ours(r) and r['pid'] == os.getpid() and g.alive(r)
                    for r in (lease, read(W/'worker.json')))
            and not any(p != W/'worker.json' for p in W.glob('*worker.json'))
            and not (W/'remaining98.stop').exists() and not any(W.glob('*-wait.json'))
            and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(), 'Changed worker, stop or lease')
    for path in W.glob('*-session.json'):
        r = read(path)
        require(g.ours(r) and not g.alive(r) and not g.alive(r.get('child')), 'Previous session active')
    require(not g.busy_reason(own_token=token) and approved.headroom()[0] >= 9216, 'ASR needs an idle 9 GiB')


def process(a, bundle, pin, files, token=None):
    qa, dest, _, root, manifest = files
    create = token is not None
    job, pcm = bundle[2], bundle[4]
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
    bundle = a.inputs()
    files = paths(bundle)
    qa, _, _, root, manifest = files
    require(sha(canonical(qa/'decoded.json')) == pin, 'Expected exact decoded.json SHA-256')
    if canonical(root/'audit.json').is_file():
        return process(a, bundle, pin, files)
    require(start is True, 'No complete mixed audit')
    fresh(qa, root, manifest)
    voice.scope(bundle[2]['n'])
    require(approved.headroom()[0] >= 9216, 'ASR needs 9 GiB')
    with a.resource('asr'):
        token = a.owned('asr')[1]['token']
        ownership(a, token)
        fresh(qa, root, manifest)
        return process(a, bundle, pin, files, token)
