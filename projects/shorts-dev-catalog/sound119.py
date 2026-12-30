"""TABS #119. Run only under the assembly owner's mix-119 reservation.

check_selection(job,rows,pcm) is a read-only check. The assembly pins
voice_cut119.py, its listening receipt and the final clock. The mix rechecks
all three against the selected takes and their independent readback.
"""
from itertools import groupby
import json
import math
import os
from pathlib import Path
import re
import shutil
import wave

from catalog_edit import M, audio_hash, ff, measure, mix_filters, once
from clock130 import RATE, digest, frame, require
import clock119 as clock
from game119 import PLAN, binding
from heard130 import encode
import revised_sound as prior
from revised_sound import (CREDIT, CREDITS, LICENSE, MUSIC, _levels, _track,
                           check_credits, pilot_ranges)
from series import A, D, P, R, W, guard, read, sha
import voice119 as voice


TOOLS = {
    **prior.TOOLS,
    'voice119.py':'aac232f0d1759a87ecee15d83d0ef891fef3d636f84f174c5907fcf28837c48f',
    'readback119.py':'6dbbff19b6b52c6fefa262bc91e1ea1d13a891adb1b0ca7a053a784d529ff859',
    'voice130.py':'8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
    'heard130.py':'676b7859791e69ca685f7b8ad7fc532761e50c7448862873f3dd5a1333ac9522',
    'clock119.py':'55137d26a763e56176d2bcc075264d323e37258ecae6a1ce4b0f84a8b2351a41',
    'game119.py':'d288d10d1e16b3453fdcd7b302cf899f5906dcfa35785b42e101a752f737787f',
    'revised_sound.py':'40b3e7a84bdcac18cc18c0b65284ab8ed466cd99fbb2ad9801fe624ba69204e9',
}
RECEIPT = 'trials/119-selected-listen-v1.json'
CUES = list(range(1,68))


def _policy():
    require(__debug__ and all(sha(binding.local(P/name,P))==pin for name,pin in TOOLS.items())
            and M==prior.M and PLAN==clock.PLAN==voice.PINS[119][0]
            and sha(voice.VOX/'voice.json')==voice.base.PROFILE
            and sha(voice.VOX/'channel_voice.py')==voice.base.DRIVER,
            'Changed TABS voice, clock or sound inputs')
    prior._policy()


def _book(root,note):
    """Read original text inventories only. The caller supplies the already checked PCM."""
    def pinned(name,pin):
        data = binding.local(root/name,D).read_bytes()
        require(digest(data)==pin,'Changed TABS evidence '+name)
        return json.loads(data)
    source = pinned('result.json',note['voice'])
    audit = pinned('asr/audit.json',note['audit'])
    request = pinned('request.json',source['inputSha'])
    voice.validate(request,read(P/'plans/119.json'))
    channel = request['channel']
    require(source['n']==audit['n']==request['n']==119 and source['nativeRate']==RATE
            and source['asrRate']==24000 and source['fingerprint']==voice.digest(request)
            and root.name=='vox-'+source['fingerprint'][:16]
            and request['adapter']==TOOLS['voice119.py'] and audit['driver']==TOOLS['readback119.py']
            and [channel[k] for k in ('profile','driver','reference','referenceText')]==
                [voice.base.PROFILE,voice.base.DRIVER,voice.base.REF,voice.base.WORDS]
            and request['planSha']==audit['plan']==PLAN and audit['voice']==note['voice']
            and audit['jobSha']==note['job'] and [r['id'] for r in audit['items']]==clock.IDS
            and all(r['clip']==0 and r['asrSha']==note['firstSourceSHA'][r['id']]
                    for r in audit['items']),'Wrong narration or readback')
    for name,pin in [('native/takes.json',source['takesSha']),('asr/job.json',audit['jobSha']),
                     ('asr/voice.asr-review.json',audit['reportSha'])]:
        require(sha(binding.local(root/name,D))==pin,'Changed TABS '+name)
    rows = {r['id']:r for r in source['items']}
    require(list(rows)==clock.IDS and len(source['items'])==18
            and all(r['file']==f'native/{k}.wav' and r['samples']==2*r['asrSamples']>0
                    for k,r in rows.items())
            and sum(r['samples'] for r in rows.values())==note['samples48'],
            'Wrong TABS take order or duration')
    return rows


def _takes(gate):
    path = binding.local(P/RECEIPT,P)
    require(path.is_file() and (P/'voice_cut119.py').is_file(),'Need full TABS listening receipt')
    import voice_cut119 as cut
    data = path.read_bytes()
    require(Path(cut.__file__).resolve()==P/'voice_cut119.py' and path==cut.LISTEN
            and digest(data)==cut.PIN==gate['listen'],'Different TABS listening selection')
    note = json.loads(data)
    require(note['n']==119 and note['plan']==PLAN and note['allCueIds']==CUES
            and note['fullRawListening'] is note['acceptedRaw'] is note['localReviewOnly'] is True
            and note['humanApproved'] is False and len(note['comments'])==18
            and not note.get('selected') and len(note['joins'])==17 and all(not j['holds']
            and abs(j['deltaDb'])<3 and 0<=j['naturalGapMs']<=650 for j in note['joins']),
            'Expected listened, intact TABS scenes and joins')
    roots = list(binding.local(A/'119',D).glob('vox-*'))
    require(len(roots)==1,'Inspect TABS narration inventory')
    rows = _book(roots[0],note)
    selection = dict(n=119,items=list(rows.values()),origins={k:note['voice'] for k in rows})
    require(digest(encode(selection))==gate['voice'],'Changed TABS take selection')
    return rows,note


def check_voice(job,pcm):
    """Validate 67 cues, 18 contiguous takes and the unpadded native endpoint."""
    gate = job['gate']
    require(type(job['n']) is int and job['n']==gate['n']==119
            and job['plan']==gate['plan']==PLAN and sha(P/'plans/119.json')==PLAN
            and job['voice']==gate['voice'] and job['audit']==gate['audit']
            and all(re.fullmatch('[0-9a-f]{64}',gate[k]) for k in ('listen','voice','audit'))
            and gate['listened'] is gate['acceptedRaw'] is True and gate['holds']==[]
            and gate['reviewed']==CUES and gate['humanApproved'] is False
            and job['humanApproved'] is job['sourceAudio'] is False and job['localReviewOnly'] is True,
            'Expected the listened, accepted local #119 assembly')
    require(all(r['verified'] is True and r['evidence'].strip() for r in gate['resolutions']),
            'Unresolved listening decision')
    samples = job['samples48']
    require(job['rate']==RATE and job['paddingSamples']==0 and job['fps']==60
            and type(samples) is int and samples>0 and len(pcm)==samples*2
            and digest(pcm)==job['pcmSha'] and job['frames']==frame(samples)
            and len(job['cues'])==67 and len(job['shots'])==18, 'Changed narration clock')
    kept,note = _takes(gate)
    expected = {(k,flag) for flag,ids in note['reviewedFlags'].items() for k in ids}
    require(len(gate['resolutions']) == len(expected)
            and {(r['shot'],r['flag']) for r in gate['resolutions']} == expected
            and all(r['evidence']==note['comments'][int(r['shot'][1:])-1] for r in gate['resolutions']),
            'Check each listening decision')
    require(job['pcmSha']==note['pcmSha'] and samples==note['samples48'],
            'Not the listened native PCM')
    plan = read(P/'plans/119.json')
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


def check_selection(job,rows,pcm):
    """Bind selected takes, audited joins and corrected words without opening media."""
    chosen,report,edits = rows
    clock._checked(chosen,report,job['gate'])
    note = read(P/RECEIPT)
    require(sha(P/RECEIPT)==job['gate']['listen'] and report['joins']==note['joins']
            and list(edits)==clock.IDS and report['wordChanges']==note['heard']
            and all(digest(edits[r['id']])==r['asrSha']
                    and r['blindAsrSha']==note['firstSourceSHA'][r['id']]
                    and r['samples48']==s['end48']-s['start48']
                    for r,s in zip(report['items'],job['shots'],strict=True)),
            'Changed TABS readback, words or joins')
    return check_voice(job,pcm)


def _edition(folder,qa,job,pcm):
    pin = prior._edition(folder,qa,job)
    programs = read(qa/'inputs.json')['programs']
    require(all(sha(binding.local(P/name,P))==programs[name] for name in
                ('voice_cut119.py',RECEIPT,'sound119.py')),'Check TABS edition sources')
    def data(name):
        return binding.local(qa/name,qa).read_bytes()
    selected,report = data('selected.json'),data('audit.json')
    require(digest(selected)==job['voice'] and digest(report)==job['audit'],'Edition evidence changed')
    rows = (json.loads(selected),json.loads(report),{k:data(k+'-words.json') for k in clock.IDS})
    return pin,check_selection(job,rows,pcm)


def verify(folder,qa,job,pcm):
    """Recheck proof, raw samples and both output digests without rebuilding."""
    _policy()
    pin,items = _edition(folder,qa,job,pcm)
    levels = read(qa/'levels.json')
    raw,track,master = (folder/k for k in ('voice.wav','mix.wav','master.m4a'))
    require(levels['gate']==pin and levels['plan']==PLAN and levels['items']==items
            and levels['frames']==job['samples48'] and levels['rate']==RATE
            and levels['pcm']==job['pcmSha'] and levels['pilot']==pilot_ranges(job)
            and levels['music']==sha(M)==MUSIC and levels['voice']==sha(raw)
            and levels['mix']==sha(track) and levels['aac']==sha(master)
            and math.isfinite(levels['correction']),'Changed #119 audio evidence')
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
        require(lease['phase']=='mix-119' and read(g.LEASE)==lease and
                all(g.ours(r) and r['pid']==os.getpid() and g.alive(r)
                    for r in (lease,read(W/'worker.json')))
                and not any(p!=W/'worker.json' for p in W.glob('*worker.json'))
                and not any(W.glob('*-wait.json')) and not (W/'remaining98.stop').exists()
                and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists(),'Lost local mix owner')
    return owned


def mix(folder,qa,job,pcm):
    """Reuse the approved channel filter chain and verify rather than replace existing levels."""
    _policy()
    gate,items = _edition(folder,qa,job,pcm)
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
    require(sha(master)==sha(attempt) and _edition(folder,qa,job,pcm)==(gate,items) and sha(M)==MUSIC,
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
