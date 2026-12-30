"""Forza #117, the existing channel bed under a verified native narration.

Call mix(folder,qa,job,pcm) inside the edition owner's mix-117 reservation.
The accepted voice selection and shutter clock supply the PCM. No recording,
source game audio, or acquisition. The shared 115/116 sound module stays frozen.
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
from game117 import PLAN
import revised_sound as prior
from revised_sound import (CREDIT, CREDITS, LICENSE, MUSIC, _edition, _levels, _track,
                           check_credits, pilot_ranges)
from series import A, P, R, W, guard, read, sha


TOOLS = {
    **prior.TOOLS,
    'game117.py': 'bb104910562d16a68a29085a43d62105d8d06815ce54f58d48ba311f5854e4a0',
    'revised_sound.py': '40b3e7a84bdcac18cc18c0b65284ab8ed466cd99fbb2ad9801fe624ba69204e9',
}
NATIVE = 'b02ae44993cadd8d68b7796a1bde3820f0599698970f04fdeaaeeb2a66962aa5'
PICKUP = '5cb1695024d5f599b81a9cc4460b481b72767c0f64ed7ab7316d401fb616f444'
SCREEN = '1bca015e636e28a165324be4c3a16d113cdf6a981101679930e574099c6017f9'
LISTEN = 'fd4338b790d57803e10bfb7f0449a3504ab9e481a50952e552358108464089cb'
VOICE = '18c9a423c52f965a5123efb0454675ef6d13deee2eb019176710a27bbf0282e5'
AUDIT = 'e85daabfa63c838b12f9ec6cc26a124eab2f1347b9cc3e2722574fb138f8edf3'


def _policy():
    require(__debug__ and all(sha(P/name)==pin for name,pin in TOOLS.items())
            and M==prior.M, 'Changed Forza sound inputs')
    prior._policy()


def _book(folder,pin):
    path = A/'117'/folder/'result.json'
    raw = path.read_bytes()
    require(digest(raw)==pin, 'Different voice inventory')
    doc = json.loads(raw)
    require(doc['n']==117 and doc['nativeRate']==RATE, 'Wrong native recording')
    return {item['id']:item for item in doc['items']}


def _takes():
    # The first voice pin identifies the untouched source inventory. The
    # listening receipt's PCM hash covers the resulting 17+1+1 sequence.
    raw = (P/'trials/117-selected-listen-v1.json').read_bytes()
    require(digest(raw)==LISTEN,'Review the selected listening receipt')
    note = json.loads(raw)
    rows = _book('vox-675826d214d74106',NATIVE)
    require(note['plan']==PLAN and note['n']==117 and note['voice']==NATIVE
            and note['fullRawListening'] and note['acceptedRaw'] and note['localReviewOnly']
            and not note['humanApproved'] and note['allCueIds']==list(range(1,72))
            and len(rows)==19 and set(note['selected'])=={'s12','s16'}
            and [k for k in rows if k not in note['selected']]==note['untouched'],
            'Wrong selected voice evidence')
    for key,folder,pin in [('s12','screen-abd9f98169098c75',SCREEN),('s16','pickup-829bca2361a1f20b',PICKUP)]:
        require(note['selected'][key]['result']==pin,'Wrong pickup')
        rows[key] = _book(folder,pin)[key]
    require(sum(r['samples'] for r in rows.values())==note['samples48'],'Selection length changed')
    return rows,note


def check_voice(job,pcm):
    """Validate 71 cues, 19 contiguous takes and the unpadded native endpoint."""
    gate = job['gate']
    require(type(job['n']) is int and job['n']==gate['n']==117
            and job['plan']==gate['plan']==PLAN and sha(P/'plans/117.json')==PLAN
            and job['voice']==gate['voice']==VOICE and job['audit']==gate['audit']==AUDIT
            and gate.get('listen')==LISTEN
            and gate['listened'] is gate['acceptedRaw'] is True and gate['holds']==[]
            and gate['reviewed']==list(range(1,72)) and not gate.get('humanApproved',False)
            and job['humanApproved'] is job['sourceAudio'] is False and job['localReviewOnly'] is True,
            'Expected the listened, accepted local #117 assembly')
    samples = job['samples48']
    require(job['rate']==RATE and job['paddingSamples']==0 and job['fps']==60
            and type(samples) is int and samples>0 and len(pcm)==samples*2
            and digest(pcm)==job['pcmSha'] and job['frames']==frame(samples)
            and len(job['cues'])==71 and len(job['shots'])==19, 'Changed narration clock')
    kept,note = _takes()
    require(job['pcmSha']==note['pcmSha'] and samples==note['samples48'],
            'Not the listened native PCM')
    plan = read(P/'plans/117.json')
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
            and math.isfinite(levels['correction']),'Changed #117 audio evidence')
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
        require(lease['phase']=='mix-117' and read(g.LEASE)==lease and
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
