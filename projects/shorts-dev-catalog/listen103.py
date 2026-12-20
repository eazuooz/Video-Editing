"""Decode the verified 103 captioned AAC for review, never the raw listening reel."""
import hashlib
from pathlib import Path
import sys
import wave

import verify103_terms as verifier
from series import P, read, reserve, sha

GATE_SHA = 'db9beccc4079aad11a6dcefbd60e7a31b34fac074e3e683cb006a026cb10c76d'
REUSE_SHA = '5f88595258da3dbca9fcd57e19a14635c112064f9a90d895f489054095df2fce'
PICKUPS = (1,2,8,11,20,29,43,45,53,55)
FRAMES = 6327
COUNT = 55
RATE = 24000
STEP = RATE//60


def require(ok, message):
    if not ok:
        raise ValueError(message)


def spans(cues, frames):
    """Half-open intervals on the 24 kHz presentation clock, including all pauses."""
    end = 0
    out = []
    for i,c in enumerate(cues, 1):
        require(all(type(c[k]) is int for k in ('id','start','count','lead','samples','silence'))
                and c['id'] == i and c['start']*STEP == end and c['count'] > 0 and c['lead'] >= 0,
                (i,'Non-contiguous cue'))
        start = end
        end += c['count']*STEP
        require(c['silence'] == end-start-c['samples'] >= c['lead']*STEP and c['samples'] > 0,
                (i,'Take outside cue'))
        out.append((start,end))
    require(len(out) == COUNT and end == frames*STEP, 'Incomplete audio clock')
    return out


def lineage(plan, cues, voice, prior, audit, reuse, revision):
    require(len(cues) == COUNT and tuple(reuse['newIds']) == PICKUPS
            and set(revision['lines']) == set(map(str,PICKUPS))
            and set(reuse['unchanged']) == {f'c{i:03}' for i in range(1,COUNT+1) if i not in PICKUPS},
            'Unexpected pickup set')
    rows = zip(plan['lines'],cues,voice['items'],prior['items'],audit['items'],strict=True)
    for i,(line,c,take,old,review) in enumerate(rows,1):
        require(line['id'] == c['id'] == take['id'] == old['id'] == review['id'] == i
                and line['shot'] == c['shot'] == take['shot'] == old['shot']
                and review['expected'] == line['ko']
                and take['textSha'] == hashlib.sha256(line['ko'].encode()).hexdigest()
                and c['file'] == take['file'] == Path(c['file']).name
                and c['samples'] == take['samples'] and take['sampleRate'] == RATE
                and c['sha256'] == take['sha256'] == review['sha256'], (i,'Take identity'))
        if i in PICKUPS:
            require(revision['lines'][str(i)] == [line['ko'],line['en']]
                    and take['textSha'] != old['textSha'] and take['sha256'] != old['sha256'],
                    (i,'Original take survived pickup'))
        else:
            name = f'c{i:03}'
            require(take == old and reuse['unchanged'][name] == audit['files'][f'asr/{name}.json'],
                    (i,'Changed carried take'))


def check_voice(e):
    gate = read(e.GATE)
    root = e.root
    require(sha(e.GATE) == e.pins['voiceGate'] == GATE_SHA and gate['rate'] == RATE
            and gate['n'] == 103 and gate['frames'] == e.timeline['frames'] == FRAMES
            and gate['reviewed'] == list(range(1,COUNT+1)) and gate['listened'] is True
            and gate['acceptedRaw'] is True and not gate['holds'] and tuple(gate['retakes']) == PICKUPS
            and gate['reused'] == COUNT-len(PICKUPS) and len(gate['mixRecheck']) == 35
            and set(PICKUPS) <= set(gate['mixRecheck']), 'Raw listening gate changed')
    spans(e.cues, FRAMES)
    timing = root/gate['timingPath']
    voice_file = root/('voice-'+e.h+'.json')
    blind = root/('blind-'+gate['voice'][:20])
    monitor = root/('monitor-'+gate['voice'][:20])
    change = P/'trials/103-voice-edit-1.json'
    require(sha(timing) == gate['timing'] == e.pins['timing'] and read(timing) == e.timeline
            and e.cues == e.timeline['cues'] and e.h == e.timeline['plan'] == gate['plan']
            and sha(voice_file) == gate['voice'] == e.pins['voice'] == e.timeline['voice']
            and sha(blind/'audit.json') == gate['audit'] == e.timeline['audit']
            and sha(blind/'reuse.json') == REUSE_SHA and [sha(change)] == gate['revisions']
            and sha(monitor/'inputs.json') == gate['monitor']
            and sha(monitor/'line-monitor.wav') == gate['rawMonitor'], 'Changed recording evidence')
    revision = read(change)
    old = root/('voice-'+revision['priorPlan']+'.json')
    voice, audit, reuse = read(voice_file), read(blind/'audit.json'), read(blind/'reuse.json')
    require(sha(old) == revision['voice'] and revision['audit'] == reuse['firstBlind']
            and voice['planSha'] == audit['plan'] == reuse['plan'] == e.h
            and voice['samples'] == gate['samples'] == sum(c['samples'] for c in e.cues)
            and audit['voice'] == reuse['voice'] == gate['voice'], 'Wrong narration revision')
    lineage(e.plan,e.cues,voice,read(old),audit,reuse,revision)
    return gate


def check_validation(e, encoded):
    """Use the current edition paths, including the actual verifier used on this pair."""
    qa = e.qa
    proof = read(qa/'validation.json')
    require(proof['encodedSha'] == sha(qa/'encoded.json') and not proof['userApproved']
            and proof['inputs'] == {name:sha(qa/name) for name in
                                    ('inputs.json','preview-check.json','levels.json')}
            and set(proof['files']) == verifier.ENCODED | verifier.EXTRAS
            and all(sha(e.dest/k) == v for k,v in proof['files'].items())
            and all(proof['files'][k] == v for k,v in encoded['files'].items()), 'Invalid master receipt')
    for name in ('captioned','clean'):
        audit = qa/(name+'-audit.json')
        doc = read(audit)
        require(sha(audit) == proof[name] and doc['verifier'] == sha(Path(verifier.__file__))
                and doc['file'] == proof['files'][name+'.mp4']
                and doc['frames'] == FRAMES and doc['decodedAudio'] == proof['audio']
                and 0 <= doc['decodedSamples']-FRAMES*800 < 1024, (name,'Audio audit changed'))
    require(len(proof['narration']) == COUNT, 'Missing decoded take checks')
    for c,t in zip(e.cues,proof['narration'],strict=True):
        start = (c['start']+c['lead'])*STEP
        require(t['id'] == c['id'] and t['start'] == start and t['end'] == start+c['samples']
                and .50 < t['correlation'] <= 1, (c['id'],'Wrong decoded narration span'))
    return sha(qa/'validation.json')


def configure():
    require(__debug__, 'Enable source checks')
    e = verifier.e
    e.configure()
    encoded = verifier.validate_encoded()
    check_voice(e)
    return e, check_validation(e, encoded)


def unchanged(e, key):
    e.unchanged()
    require(key == sha(e.qa/'validation.json') and key == check_validation(e, verifier.validate_encoded()),
            'Edition changed during readback')


def source(e, wav):
    return dict(aac=sha(e.media/'master.m4a'), file=sha(e.dest/'captioned.mp4'),
                pcm=sha(wav), source=sha(Path(__file__)))


def pcm(path, frames):
    with wave.open(str(path),'rb') as w:
        require(w.getparams()[:4] == (1,2,RATE,frames*STEP) and w.getcomptype() == 'NONE',
                'Wrong monitoring PCM format')
        data = w.readframes(w.getnframes())
    require(len(data) == frames*STEP*2, 'Truncated monitoring PCM')
    return data


def checked_copy(e):
    wav = e.qa/'listen-24k.wav'
    doc = read(e.qa/'listening-source.json')
    require(doc == source(e,wav) and doc['aac'] == read(e.qa/'levels.json')['aac']
            and doc['file'] == read(e.qa/'validation.json')['files']['captioned.mp4'],
            'Listening copy does not belong to this edition')
    return doc, pcm(wav, e.timeline['frames'])


def run():
    with reserve('listen-103'):
        e, key = configure()
        wav = e.qa/'listen-24k.wav'
        proof = e.qa/'listening-source.json'
        if not proof.exists():
            if wav.exists():
                raise FileExistsError('Inspect partial listening copy')
            e.ff('-i',e.dest/'captioned.mp4','-map','0:a:0','-af',
                 f'aresample={RATE},atrim=end_sample={FRAMES*STEP}',
                 '-ac','1','-ar',str(RATE),'-c:a','pcm_s16le',wav)
            pcm(wav, FRAMES)
            unchanged(e,key)
            e.film103.once(proof,source(e,wav))
        doc, _ = checked_copy(e)
        print('Decoded captioned audio', doc['pcm'])


if __name__ == '__main__':
    if len(sys.argv) != 1 or not __debug__:
        raise SystemExit('Use listen103.py with no arguments and checks enabled')
    run()
