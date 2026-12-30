"""Tetris Effect #120. Blind AAC review of 19 whole takes and 18 joins.

run(a, decoded_sha) rechecks existing evidence. Only start=True can reserve
resources. Corrections to the raw readback never enter the mixed recognizer.
"""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
import sys

from clock130 import digest, frame, require
from game120 import PLAN
from heard130 import encode
from mixed130 import blind, canonical, decode, mix103
import readback120
import revised_mixed as prior
from revised_mixed import fresh
from series import P, approved, read, sha
import sound_pick120 as sound
import voice120 as voice


SOURCE = {
    **prior.SOURCE, **sound.TOOLS,
    'revised_mixed.py':'1ff8b1927aa7572c1fa3329701f5052119dff55e1c997ca169e2a1fd1e2fc5de',
    'sound_pick120.py':'5f6f11afae42ab2bafce23a02107fe8aa87bec8217b3b1d5e54b3a7ba29c8942',
}
PROGRAMS = (*sound.TOOLS,'assembly120.py','voice_cut120.py',sound.RECEIPT,'sound_pick120.py',
            'finish120.py','trials/120-copy-v1.json')
TAKES = tuple(sound.clock.IDS)
CANDIDATES = tuple(sound.PICKS)


def lesson(job):
    require(type(job['n']) is int and job['n']==120 and job['plan']==PLAN==sound.PLAN
            and voice.LOCKS[120]==('bind120',68,19),'Wrong Tetris Effect lesson')


def ownership(a,token):
    prior.ownership(a,token)
    voice.scope(120)


def _private_engine():
    """Reuse the catalog reader without changing the shared module's scope."""
    src = canonical(P/'revised_mixed.py')
    require(__debug__ and sha(src)==SOURCE[src.name],'Changed blind reader')
    spec = spec_from_file_location('_tetris_effect_mixed',src)
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    reader.PINS,reader.voice,reader.ownership = {120:PLAN},voice,ownership
    return reader


_engine = _private_engine()
_base_spans,_base_report = _engine.spans,_engine.report
measure,identity = _engine.measure,_engine.identity


def paths(bundle):
    lesson(bundle[2])
    return _engine.paths(bundle)


def spans(job):
    lesson(job)
    require(job['fps']==60 and job['rate']==48000 and job['paddingSamples']==0
            and job['sourceAudio'] is job['humanApproved'] is False and job['localReviewOnly'] is True
            and frame(job['samples48'])==job['frames'] and all(type(s['end48']) is int for s in job['shots'])
            and all(a['end48']<=b['start48'] for a,b in zip(job['cues'],job['cues'][1:])),
            'Incomplete or modified Tetris Effect clock')
    return _base_spans(job)


def report(root,job,meta,monitor,records,stats):
    lesson(job)
    require([r['take'] for r in records]==list(TAKES)
            and [(j['before'],j['after']) for j in stats['joins']]==list(zip(TAKES,TAKES[1:])),
            'Incomplete or reordered mix readback')
    return _base_report(root,job,meta,monitor,records,stats)


def _origins(note):
    """The comparison had six candidates. Only selected takes may change sources."""
    picked = note['selected']
    first, used = note['firstSourceSHA'], note['selectedSourceSHA']
    require(isinstance(picked,list) and picked and picked==[k for k in CANDIDATES if k in picked]
            and set(first)==set(used)==set(TAKES) and note['pickup']!=note['voice']==sound.clock.ORIGINAL
            and all(re.fullmatch('[0-9a-f]{64}',v) for v in
                    (note['voice'],note['pickup'],*first.values(),*used.values()))
            and all((first[k]!=used[k])==(k in picked) for k in TAKES),
            'Wrong pickup order, book or blind transcript')
    return {k:note['pickup'] if k in picked else note['voice'] for k in TAKES}


def _selected(job, chosen, audit, book, note, words, listen_pin):
    spans(job)
    gate = job['gate']
    origins = _origins(note)
    require(digest(encode(chosen))==job['voice']==gate['voice']
            and digest(encode(audit))==job['audit']==gate['audit']
            and list(book)==list(TAKES) and chosen['items']==list(book.values())
            and job['pcmSha']==note['pcmSha'] and job['samples48']==note['samples48']
            and chosen['n']==audit['n']==gate['n']==120
            and len(job['shots'])==len(chosen['items'])==len(audit['items'])==19
            and audit['plan']==gate['plan']==PLAN and chosen['origins']==origins
            and gate['listened'] is gate['acceptedRaw'] is True and gate['humanApproved'] is False
            and gate['holds']==[] and audit['mapped']==gate['reviewed']==sound.CUES
            and audit['listen']==gate['listen']==listen_pin and len(audit['joins'])==18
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
    require(job['gate']==gate, 'Changed Tetris Effect listening record')
    book,note = sound._takes(gate)
    sound.clock._checked(chosen,audit,gate)
    words = {k:sha(canonical(qa/(k+'-words.json'))) for k in TAKES}
    _selected(job,chosen,audit,book,note,words,sha(canonical(P/sound.RECEIPT)))


def _programs(meta, job, edition):
    lesson(job)
    programs = meta['programs']
    require(digest(encode(meta))==edition and meta['clock']==digest(encode(job))
            and meta['n']==120 and meta['plan']==PLAN==sound.PLAN
            and meta['voice']==job['voice'] and meta['audit']==job['audit']
            and meta['pcm']==job['pcmSha'] and meta['frameCount']==job['frames']
            and meta['localReviewOnly'] is True and meta['humanApproved'] is False
            and set(PROGRAMS)<=programs.keys() and programs[sound.RECEIPT]==job['gate']['listen']
            and all(isinstance(programs[k],str) and re.fullmatch('[a-f0-9]{64}',programs[k]) for k in PROGRAMS)
            and all(programs[k]==SOURCE[k] for k in programs.keys() & SOURCE.keys()),
            'Expected the current pickup edition and program hashes')
    return dict(SOURCE, **{k:programs[k] for k in PROGRAMS})


def _decoded(proof, job, encoded, edition, sources):
    lesson(job)
    identity(proof,job,encoded,edition)
    require(proof['verifier']==sources['finish120.py']
            and proof['copy']==sources['trials/120-copy-v1.json']
            and proof['coverage']==dict(game=job['gameFrames'],unity=job['engineFrames'],sourceAudio=False)
            and job['gameFrames']+job['engineFrames']==job['frames'],
            'Different decoder, copy or picture coverage')


def inputs(a, bundle, pin, files):
    edition,meta,job = bundle[:3]
    qa,dest,media,_,_ = files
    lesson(job)
    require(type(a.n) is int and a.n==120 and files==paths(bundle), 'Check local pickup edition')
    readback120.sources()
    sources = _programs(meta,job,edition)
    sound._policy()
    driver = sys.modules[type(a).__module__]
    require(__debug__ and Path(driver.__file__).resolve()==P/'assembly120.py'
            and driver.CLOCK==meta['clock'] and sha(blind.RUNNER)==mix103.RUNNER_SHA
            and all(Path(module.__file__).resolve()==P/(module.__name__+'.py')
                    for module in (prior,sound,readback120,voice))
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


# Bind only this private reader to the exact approved edition and audit.
_engine.spans,_engine.report,_engine.inputs = spans,report,inputs


def process(a,bundle,pin,files,token=None):
    if token is not None:
        ownership(a,token)
        fresh(files[0],files[3],files[4])
    return _engine.process(a,bundle,pin,files,token)


def run(a, pin, start=False):
    """Use decoded.json SHA-256. Recheck completed output without repeating recognition."""
    require(type(a.n) is int and a.n==120 and type(start) is bool and isinstance(pin,str)
            and re.fullmatch('[a-f0-9]{64}',pin),'Expected #120 and decoded SHA-256')
    bundle = a.inputs()
    files = paths(bundle)
    qa, _, _, root, manifest = files
    require(sha(canonical(qa/'decoded.json')) == pin, 'Expected exact decoded.json SHA-256')
    if canonical(root/'audit.json').is_file():
        return process(a, bundle, pin, files)
    require(start is True, 'No complete mixed audit')
    fresh(qa, root, manifest)
    voice.scope(120)
    require(approved.headroom()[0] >= 9216, 'ASR needs 9 GiB')
    with a.resource('asr'):
        token = a.owned('asr')[1]['token']
        ownership(a, token)
        fresh(qa, root, manifest)
        return process(a, bundle, pin, files, token)
