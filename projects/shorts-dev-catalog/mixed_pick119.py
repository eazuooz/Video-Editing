"""TABS #119 independent readback of the released cut's two identical AAC streams.

run(a, decoded_sha) checks an existing audit only. start=True can create one
under the original resource reservation. Neither first-pass corrections nor
pickup transcripts go into the recognition request. The selected native takes
are used to compare levels, and a separate final listening pass is required.
"""
import os
from pathlib import Path
import re
import subprocess
import sys

import mixed119 as original
from mixed119 import identity, lesson, paths, spans, measure, report
from mixed130 import blind, canonical, decode, mix103, wav
from revised_mixed import fresh, ownership
from heard130 import encode
from clock130 import digest, require
from game119 import PLAN
from series import P, R, approved, read, sha
from voice130 import save
import readback119
import sound_pick119 as sound
import voice119 as voice


SOURCE = {
    **original.SOURCE, **sound.TOOLS,
    'mixed119.py':'56bcf9115ce62b56ef07960a9f1d6e56d3cb467960bd4a287e8c349d34f8d100',
    'finish119.py':'b01d2ce94b085dbe6a0e419ba3ce5bbb69180b9e04525be643b974ff49e4208a',
    'sound_pick119.py':'550671cc63b13e3a2c0d20b9a32a9f235dba9b5eb808df3bc9e9ef6c3d667719',
    'trials/119-copy-v1.json':'f29fb2b93cc1ba32cadc0857b755cc3f821817df95fca5d135f862d1dd01364c',
    'plans/119.json':PLAN,
}
PROGRAMS = ('assembly119.py','voice_cut119.py',sound.RECEIPT,'revision_clock.py',
            'sound_pick119.py','clock119.py','game119.py','plans/119.json',
            'clock_pick119.py','game_pick119.py','finish_pick119.py')
TAKES = tuple(f's{i:02}' for i in range(1,19))
CANDIDATES = ('s02','s04','s06','s11')


def _origins(note):
    """The comparison had four candidates. Only selected takes may change sources."""
    picked = note['selected']
    first, used = note['firstSourceSHA'], note['selectedSourceSHA']
    require(picked and picked==[k for k in CANDIDATES if k in picked]
            and set(first)==set(used)==set(TAKES) and note['pickup']!=note['voice']
            and all(re.fullmatch('[0-9a-f]{64}',v) for v in
                    (note['voice'],note['pickup'],*first.values(),*used.values()))
            and all((first[k]!=used[k])==(k in picked) for k in TAKES),
            'Wrong pickup order, book or blind transcript')
    return {k:note['pickup'] if k in picked else note['voice'] for k in TAKES}


def _selected(job, chosen, audit, book, note, words, listen_pin):
    lesson(job)
    spans(job)
    gate = job['gate']
    origins = _origins(note)
    require(digest(encode(chosen))==job['voice']==gate['voice']
            and digest(encode(audit))==job['audit']==gate['audit']
            and list(book)==list(TAKES) and chosen['items']==list(book.values())
            and job['pcmSha']==note['pcmSha'] and job['samples48']==note['samples48']
            and chosen['n']==audit['n']==gate['n']==119
            and len(job['shots'])==len(chosen['items'])==len(audit['items'])==18
            and audit['plan']==gate['plan']==PLAN and chosen['origins']==origins
            and gate['listened'] is gate['acceptedRaw'] is True and gate['humanApproved'] is False
            and gate['holds']==[] and audit['mapped']==gate['reviewed']==list(range(1,68))
            and audit['listen']==gate['listen']==listen_pin and len(audit['joins'])==17
            and audit['joins']==note['joins'] and audit['wordChanges']==note['heard'],
            'Changed selection or listening proof')
    for k,s,v,r in zip(TAKES,job['shots'],chosen['items'],audit['items'],strict=True):
        require(k==s['id']==r['id']==v['id'] and s['shot']==v['shot']==r['shot']
                and s['file']==v['file']==f'native/{k}.wav' and v['sha256']==s['sha256']
                and v['samples']==s['end48']-s['start48']==r['samples48']
                and r['blindAsrSha']==note['selectedSourceSHA'][k]
                and words[k]==r['asrSha'], 'Changed take or word record '+k)


def selection(qa, job):
    """Recheck the local listening evidence independently of the final blind input."""
    chosen, audit, gate = (read(canonical(qa/k)) for k in ('selected.json','audit.json','listening.json'))
    require(job['gate']==gate, 'Changed TABS listening record')
    book,note = sound._takes(gate)
    words = {k:sha(canonical(qa/(k+'-words.json'))) for k in TAKES}
    _selected(job,chosen,audit,book,note,words,sha(canonical(P/sound.RECEIPT)))


def _programs(meta, job, edition):
    programs = meta['programs']
    require(digest(encode(meta))==edition and meta['clock']==digest(encode(job))
            and meta['n']==119 and meta['plan']==PLAN==sound.PLAN
            and meta['voice']==job['voice'] and meta['audit']==job['audit']
            and meta['pcm']==job['pcmSha'] and meta['frameCount']==job['frames']
            and meta['localReviewOnly'] is True and meta['humanApproved'] is False
            and set(PROGRAMS)<=programs.keys() and programs[sound.RECEIPT]==job['gate']['listen']
            and all(programs[k]==SOURCE[k] for k in programs.keys() & SOURCE.keys()),
            'Expected the current pickup edition and program hashes')
    return dict(SOURCE, **{k:programs[k] for k in PROGRAMS})


def _decoded(proof, job, encoded, edition, sources):
    identity(proof,job,encoded,edition)
    require(proof['verifier']==sources['finish_pick119.py']
            and proof['copy']==sources['trials/119-copy-v1.json']
            and proof['coverage']==dict(game=job['gameFrames'],unity=job['engineFrames'],sourceAudio=False)
            and job['gameFrames']+job['engineFrames']==job['frames'],
            'Different decoder, copy or picture coverage')


def inputs(a, bundle, pin, files):
    edition,meta,job = bundle[:3]
    qa,dest,media,_,_ = files
    lesson(job)
    require(a.n==119 and files==paths(bundle), 'Check local pickup edition')
    readback119.sources()
    sources = _programs(meta,job,edition)
    driver = sys.modules[type(a).__module__]
    require(__debug__ and Path(driver.__file__).resolve()==P/'assembly119.py'
            and driver.CLOCK==meta['clock'] and sha(blind.RUNNER)==mix103.RUNNER_SHA
            and all(Path(module.__file__).resolve()==P/(module.__name__+'.py')
                    for module in (original,sound,readback119,voice))
            and all(sha(canonical(P/name))==value for name,value in sources.items())
            and (blind.speech.model/'model.safetensors').is_file(), 'Review tools changed')
    a.verify(bundle)
    selection(qa,job)
    require(sha(canonical(qa/'inputs.json'))==edition and read(qa/'inputs.json')==meta
            and sha(canonical(qa/'timeline.json'))==meta['clock']
            and sha(canonical(qa/'subtitles.json'))==meta['subtitles']
            and sha(canonical(qa/'english.json'))==meta['english']
            and sha(canonical(qa/'decoded.json'))==pin, 'Edition or decoded receipt changed')
    proof = read(qa/'decoded.json')
    _decoded(proof,job,sha(canonical(qa/'encoded.json')),edition,sources)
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
        voice.scope(119)
        ownership(a, token)
        subprocess.run([blind.PYTHON, '-B', '-u', '-X', 'utf8', blind.RUNNER, '--project', P.name,
                        '--manifest', manifest.relative_to(R), '--device', 'cuda', '--model', blind.speech.model],
                       cwd=R, env=dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1'),
                       creationflags=subprocess.CREATE_NO_WINDOW, check=True)
        ownership(a, token)
        voice.scope(119)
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
    require(type(a.n) is int and a.n==119 and type(start) is bool and isinstance(pin,str)
            and re.fullmatch('[a-f0-9]{64}',pin),'Expected #119 and decoded SHA-256')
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
