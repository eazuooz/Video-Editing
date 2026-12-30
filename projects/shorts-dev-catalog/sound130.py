"""V3 local mix for the exact 48 kHz episode 130 voice clock. Call inside a reserved job."""
import os
from pathlib import Path
import shutil
import wave

import soundfile as sf
from catalog_edit import M, ff, measure, mix_filters, audio_hash, once
from clock130 import RATE, IDS, PLAN, frame, digest, require
from series import A, P, Q, W, guard, read, sha

MUSIC = '06ddb8d0f2aa82e499ab2cb398b8a241c626d9d3da82bbaf274d1178435f8c08'


def check_voice(job, pcm):
    n = job['samples48']
    gate = job['gate']
    require(job['n']==130 and job['plan']==gate['plan']==PLAN and job['localReviewOnly']
            and not job['sourceAudio'] and not job['humanApproved']
            and gate['listened'] and gate['acceptedRaw'] and not gate['holds']
            and gate['reviewed']==list(range(1,61)) and gate['audit']==job['audit']
            and gate['voice']==job['voice'] and job['paddingSamples']==0,
            'Reviewed original voice required')
    require(job['rate']==RATE and len(pcm)==n*2 and job['pcmSha']==digest(pcm)
            and job['fps']==60 and job['frames']==frame(n),
            'Voice clock differs from edit')
    at = 0
    items = []
    for ident,s in zip(IDS,job['shots'],strict=True):
        end = s['end48']
        require(s['id']==ident and at==s['start48']<end<=n and
                s['start']==frame(at) and s['count']==frame(end)-frame(at),
                'A take was clipped or shifted')
        items.append(dict(id=ident,source=s['sha256'],start48=at,end48=end,
                          pcm=digest(pcm[at*2:end*2])))
        at=end
    require(at==n, 'Wrong end of voice')
    return items


def verify(folder, qa, job, pcm):
    levels = read(qa/'levels.json')
    raw,mix,master = (folder/name for name in ('voice.wav','mix.wav','master.m4a'))
    items = check_voice(job,pcm)
    require(levels['plan']==PLAN and levels['frames']==job['samples48']
            and levels['items']==items and levels['pcm']==job['pcmSha']
            and levels['voice']==sha(raw) and levels['music']==sha(M)==MUSIC
            and levels['mix']==sha(mix) and levels['aac']==sha(master)
            and levels['gate']==sha(qa/'inputs.json') and
            float(levels['final']['input_tp'])<=-1.5,'Changed or excessive mix')
    with wave.open(str(raw)) as f:
        require(f.getparams()[:5]==(1,2,RATE,job['samples48'],'NONE')
                and f.readframes(f.getnframes())==pcm,'Modified native narration')
    info=sf.info(mix)
    require((info.frames,info.channels,info.samplerate)==(job['samples48'],2,RATE),
            'Master sample count')
    return levels


def mix(folder,qa,job,pcm):
    """Keep originals intact. One constant gain, music ducking and an AAC peak check."""
    items = check_voice(job,pcm)
    require(sha(M)==MUSIC and sha(P/'plans/130.json')==PLAN,'Recheck approved media')
    g = guard()
    require(folder.parent==A/'130' and qa.parent==Q/'130'
            and qa.name=='edition-'+folder.name and len(folder.name)==20
            and all(s in '0123456789abcdef' for s in folder.name)
            and folder.resolve()==A.resolve()/'130'/folder.name and
            qa.resolve()==Q.resolve()/'130'/qa.name, 'Wrong edition')
    lease = read(g.LEASE)
    def owned():
        require(lease['phase']=='mix-130' and read(g.LEASE)['token']==lease['token']
                and all(g.ours(r) and r['pid']==os.getpid() and g.alive(r)
                        for r in (lease,read(W/'worker.json')))
                and not (W/'remaining98.stop').exists(),'Mix owner changed')
    owned()
    gate = sha(qa/'inputs.json')
    if (qa/'levels.json').exists():
        return verify(folder,qa,job,pcm)
    require(not folder.exists(),'Inspect existing audio before any restart')
    folder.mkdir()
    n = job['samples48']
    raw,track,master = (folder/name for name in ('voice.wav','mix.wav','master.m4a'))
    with raw.open('xb') as dst,wave.open(dst,'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','not compressed'))
        f.writeframes(pcm)
    voice = measure(raw)
    bg = measure(M,music_samples=n)
    gain = -16-float(voice['input_i'])
    bed = -32-float(bg['input_i'])
    owned()
    ff('-i',raw,'-stream_loop','-1','-ss','13','-i',M,'-filter_complex',mix_filters(n,gain,bed),
       '-map','[mix]','-c:a','pcm_f32le',track)
    info = sf.info(track)
    require((info.frames,info.channels,info.samplerate)==(n,2,RATE), 'Lost voice coverage')
    correction = 0.
    for i in range(3):
        owned()
        attempt = folder/f'test-{i}.m4a'
        ff('-i',track,'-af',f'volume={correction}dB','-c:a','aac','-b:a','256k',attempt)
        final = measure(attempt)
        if float(final['input_tp'])<=-1.5:
            break
        correction += -1.85-float(final['input_tp'])
    else:
        raise ValueError('AAC true peak')
    with attempt.open('rb') as src,master.open('xb') as dst:
        shutil.copyfileobj(src,dst)
    require(sha(master)==sha(attempt) and sha(qa/'inputs.json')==gate, 'Master changed')
    owned()
    once(qa/'levels.json',dict(plan=PLAN,gate=gate,items=items,voice=sha(raw),
         pcm=job['pcmSha'],music=MUSIC,background=bg,gainDb=gain,musicGainDb=bed,
         narration=voice,frames=n,rate=RATE,correction=correction,final=final,mix=sha(track),
         aac=sha(master),masterPackets=audio_hash(master),musicStart=13,fadeIn=.18,fadeOut=.75,
         musicDucked=True,voicePadding=0,voiceStretch=False,localReviewOnly=True))
    return verify(folder,qa,job,pcm)
