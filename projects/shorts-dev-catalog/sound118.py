"""skribbl.io #118, the existing channel bed under a verified native narration.

Call mix(folder,qa,job,pcm) inside the edition owner's mix-118 reservation.
The accepted voice selection and desk clock supply the PCM. No recording,
source game audio, or acquisition. No previous sound module changes.
"""
from itertools import groupby
import json
import math
import os
import re
import shutil
import wave

from catalog_edit import M, audio_hash, ff, measure, mix_filters, once
from clock130 import RATE, digest, frame, require
from game118 import PLAN
import revised_sound as prior
from revised_sound import (CREDIT, CREDITS, LICENSE, MUSIC, _edition, _levels, _track,
                           check_credits, pilot_ranges)
from series import A, P, R, W, guard, read, sha


TOOLS = {
    **prior.TOOLS,
    'voice_cut118.py': '9b4c313ee9784d276a6803aac8c7ae7edc29740da44717c8f4f9d8c13be8125a',
    'clock118.py': '4c4f8410c7a182221aca82056606420e4a2e703bd0156dbdf924efb0fe41078e',
    'game118.py': 'e19abcd54e44257bb012c2c4d82be6e79611d2a85cab49802448c1d523d964ec',
    'revised_sound.py': '40b3e7a84bdcac18cc18c0b65284ab8ed466cd99fbb2ad9801fe624ba69204e9',
}
ROOT = A/'118/vox-7807a0e612bdb004'
NATIVE = 'fb48a7606c969c9a2b4e4591c1038253f519382e7a3ec3cc61919928299d34d6'
BLIND = 'c5a5a9824bd950c633cb4236169078f802152b3ab389e4aa58406d49a60ff8db'
LISTEN = 'd75b4aa47920aa586052c095b66a9344b72425d92a2e6e0e7a3f3503dcbdfd1b'
VOICE = '2d49253be028948aad1860aa107cf021860ba7ed391b480bcbf5a8816a8405bd'
AUDIT = 'a9a1281ea62f5113a6db7abab043b2f7e93620e8847ca6c043a7500a2f8aacc2'
CUES = list(range(1,68))


def _policy():
    require(__debug__ and all(sha(P/name)==pin for name,pin in TOOLS.items())
            and M==prior.M, 'Changed skribbl.io sound inputs')
    prior._policy()


def _pinned(file,expected):
    data = file.read_bytes()
    require(digest(data)==expected,'Different audio evidence '+file.name)
    return json.loads(data)


def _book():
    """Check the original 18 scene records without opening any media."""
    voice = _pinned(ROOT/'result.json',NATIVE)
    audit = _pinned(ROOT/'asr/audit.json',BLIND)
    request = _pinned(ROOT/'request.json',voice['inputSha'])
    require(voice['n']==audit['n']==request['n']==118 and voice['nativeRate']==RATE
            and request['planSha']==audit['plan']==PLAN and audit['voice']==NATIVE
            and sha(ROOT/'native/takes.json')==voice['takesSha']
            and sha(ROOT/'asr/job.json')==audit['jobSha']
            and sha(ROOT/'asr/voice.asr-review.json')==audit['reportSha'], 'Wrong take or ASR inventory')
    rows = {r['id']:r for r in voice['items']}
    require(list(rows)==[f's{i:02}' for i in range(1,19)] and len(voice['items'])==18
            and all(r['file']==f'native/{k}.wav' for k,r in rows.items())
            and sum(r['samples'] for r in rows.values())==6011520, 'Wrong narration set')
    return rows


def _takes():
    note = _pinned(P/'trials/118-selected-listen-v1.json',LISTEN)
    rows = _book()
    require(note['plan']==PLAN and note['n']==118 and note['voice']==NATIVE and note['audit']==BLIND
            and note['fullRawListening'] is note['acceptedRaw'] is note['localReviewOnly'] is True
            and note['humanApproved'] is False and note['allCueIds']==CUES
            and note['job']==sha(ROOT/'asr/job.json') and note['samples48']==6011520,
            'Expected reviewed original readings only')
    return rows,note


def check_voice(job,pcm):
    """Validate 67 cues, 18 contiguous takes and the unpadded native endpoint."""
    gate = job['gate']
    require(type(job['n']) is int and job['n']==gate['n']==118
            and job['plan']==gate['plan']==PLAN and sha(P/'plans/118.json')==PLAN
            and job['voice']==gate['voice']==VOICE and job['audit']==gate['audit']==AUDIT
            and gate.get('listen')==LISTEN
            and gate['listened'] is gate['acceptedRaw'] is True and gate['holds']==[]
            and gate['reviewed']==CUES and not gate.get('humanApproved',False)
            and job['humanApproved'] is job['sourceAudio'] is False and job['localReviewOnly'] is True,
            'Expected the listened, accepted local #118 assembly')
    require(all(r['verified'] is True and r['evidence'].strip() for r in gate['resolutions']),
            'Unresolved listening decision')
    samples = job['samples48']
    require(job['rate']==RATE and job['paddingSamples']==0 and job['fps']==60
            and type(samples) is int and samples>0 and len(pcm)==samples*2
            and digest(pcm)==job['pcmSha'] and job['frames']==frame(samples)
            and len(job['cues'])==67 and len(job['shots'])==18, 'Changed narration clock')
    kept,note = _takes()
    expected = {(k,flag) for flag,ids in note['reviewedFlags'].items() for k in ids}
    require(len(gate['resolutions']) == len(expected)
            and {(r['shot'],r['flag']) for r in gate['resolutions']} == expected
            and all(r['evidence']==note['comments'][int(r['shot'][1:])-1] for r in gate['resolutions']),
            'Check each listening decision')
    require(job['pcmSha']==note['pcmSha'] and samples==note['samples48'],
            'Not the listened native PCM')
    plan = read(P/'plans/118.json')
    blocks = groupby(plan['lines'],key=lambda line:line['shot'])
    pos,items = 0,[]
    for i,((name,group),shot) in enumerate(zip(blocks,job['shots'],strict=True),1):
        key,lines,end = f's{i:02}',list(group),shot['end48']
        require(shot['id']==key and shot['shot']==name and shot['cues']==[r['id'] for r in lines]
                and shot['file']==f'native/{key}.wav' and re.fullmatch('[a-f0-9]{64}',shot['sha256'])
                and type(end) is int and end%2==0 and pos==shot['start48']<end<=samples
                and shot['start']==frame(pos) and shot['count']==frame(end)-frame(pos),
                'Moved or clipped native take '+key)
        source = kept[key]
        require(source['sha256']==shot['sha256'] and source['samples']==end-pos
                and source['shot']==name, 'Changed selected recording '+key)
        at = pos
        for line in lines:
            c = job['cues'][line['id']-1]
            require(c['take']==key and all(c[k]==line[k] for k in ('id','shot','ko','en'))
                    and at<=c['start48']<c['end48']<=end
                    and c.get('sourceAudio',False) is False, 'Changed spoken text, order or audio source')
            at = c['end48']
        items.append(dict(id=key,source=shot['sha256'],start48=pos,end48=end,pcm=digest(pcm[2*pos:2*end])))
        pos = end
    require(pos==samples, 'Trailing or missing narration')
    return items


def verify(folder,qa,job,pcm):
    """Recheck proof, raw samples and both output digests without rebuilding."""
    items = check_voice(job,pcm)
    _policy()
    pin = _edition(folder,qa,job)
    levels = read(qa/'levels.json')
    raw,track,master = (folder/k for k in ('voice.wav','mix.wav','master.m4a'))
    require(levels['gate']==pin and levels['plan']==PLAN and levels['items']==items
            and levels['frames']==job['samples48'] and levels['rate']==RATE
            and levels['pcm']==job['pcmSha'] and levels['pilot']==pilot_ranges(job)
            and levels['music']==sha(M)==MUSIC and levels['voice']==sha(raw)
            and levels['mix']==sha(track) and levels['aac']==sha(master)
            and math.isfinite(levels['correction']),'Changed #118 audio evidence')
    _levels(levels)
    with wave.open(str(raw)) as f:
        require(f.getparams()[:5]==(1,2,RATE,job['samples48'],'NONE')
                and f.readframes(f.getnframes())==pcm, 'Modified narration')
    _track(track,job['samples48'])
    return levels


def _owner():
    g = guard()
    lease = read(g.LEASE)
    def owned():
        require(lease['phase']=='mix-118' and read(g.LEASE)==lease and
                all(g.ours(r) and r['pid']==os.getpid() and g.alive(r)
                    for r in (lease,read(W/'worker.json')))
                and not any(p!=W/'worker.json' for p in W.glob('*worker.json'))
                and not any(W.glob('*-wait.json')) and not (W/'remaining98.stop').exists()
                and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(),'Lost local mix owner')
    return owned


def mix(folder,qa,job,pcm):
    """Reuse the approved channel filter chain and verify rather than replace existing levels."""
    items = check_voice(job,pcm)
    gate = _edition(folder,qa,job)
    _policy()
    owned = _owner()
    owned()
    if (qa/'levels.json').exists():
        return verify(folder,qa,job,pcm)
    require(not folder.exists() and sha(M)==MUSIC,'Prior audio or changed library track')
    samples = job['samples48']
    folder.mkdir()
    raw,track,master = (folder/name for name in ('voice.wav','mix.wav','master.m4a'))
    with raw.open('xb') as dst,wave.open(dst,'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','not compressed'))
        f.writeframes(pcm)
    owned()
    voice = measure(raw)
    owned()
    bg = measure(M,music_samples=samples)
    gain,bed = -16-float(voice['input_i']),-32-float(bg['input_i'])
    owned()
    ff('-i',raw,'-stream_loop','-1','-ss','13','-i',M,'-filter_complex',mix_filters(samples,gain,bed),
       '-map','[mix]','-c:a','pcm_f32le',track)
    _track(track,samples)
    correction = 0.
    for i in range(3):
        owned()
        attempt = folder/f'test-{i}.m4a'
        ff('-i',track,'-af',f'volume={correction}dB','-c:a','aac','-b:a','256k',attempt)
        owned()
        final = measure(attempt)
        if float(final['input_tp'])<=-1.5:
            break
        correction += -1.85-float(final['input_tp'])
    else:
        raise ValueError('AAC true peak')
    owned()
    with attempt.open('rb') as src,master.open('xb') as dst:
        shutil.copyfileobj(src,dst)
    require(sha(master)==sha(attempt) and _edition(folder,qa,job)==gate and sha(M)==MUSIC,
            'Changed master, source or edition')
    owned()
    levels = dict(plan=PLAN,gate=gate,items=items,voice=sha(raw),pcm=job['pcmSha'],
                  music=MUSIC,musicLicense=LICENSE,musicCredits=CREDITS,background=bg,
                  gainDb=gain,musicGainDb=bed,narration=voice,frames=samples,rate=RATE,
                  correction=correction,final=final,mix=sha(track),aac=sha(master),
                  masterPackets=audio_hash(master),musicStart=13,fadeIn=.18,fadeOut=.75,
                  musicDucked=True,voicePadding=0,voiceStretch=False,sourceAudio=False,
                  localReviewOnly=True,pilot=pilot_ranges(job))
    _levels(levels)
    owned()
    once(qa/'levels.json',levels)
    return verify(folder,qa,job,pcm)
