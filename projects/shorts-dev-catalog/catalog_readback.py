"""Cue-by-cue audit of the AAC decoded from a verified captioned cut.

The caller reserves ASR before entering run(). Inputs to the recognizer have
empty prompts. Every sample, including the gaps, belongs to exactly one cue.
"""
import os
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np
import soundfile as sf

import catalog_edit as cut
from continuity103 import windows
from listen103 import RATE, STEP, pcm, require
import mix103 as mix
from series import A, P, Q, R, read, sha
from verify103_terms import compare_speech


def spans(cues, frames, takes):
    end=0
    out=[]
    for i,(c,t) in enumerate(zip(cues,takes,strict=True),1):
        start=end
        require(all(type(c[k]) is int for k in ('id','start','count','lead','samples','silence'))
                and c['id']==t['id']==i and c['start']*STEP==start and c['count']>0
                and c['silence']==c['count']*STEP-c['samples']>=c['lead']*STEP>=0
                and c['samples']>0 and Path(c['file']).name==c['file'], (i,'Take clock'))
        origin=start+c['lead']*STEP
        end=start+c['count']*STEP
        require(t['start']==origin and t['end']==origin+c['samples'] and .50<=t['correlation']<=1,
                (i,'Decoded voice outside take'))
        out.append((start,origin,end))
    require(out and end==frames*STEP,'Incomplete audio track')
    return out


def runner(e):
    raw=Q/str(e.n)/('blind-'+e.pins['voice'][:20])/'audit.json'
    require(sha(raw)==e.timeline['audit'] and read(raw)['runner']==mix.RUNNER_SHA==sha(mix.RUNNER)
            and read(raw)['model']==mix.model.name and mix.model.is_dir(),'ASR source changed')


def locations(e):
    key=e.qa.name.removeprefix('edition-')
    require(e.qa==Q/str(e.n)/('edition-'+key) and len(key)==20
            and all(c in '0123456789abcdef' for c in key), 'Unexpected edition')
    return e.qa/'mix-readback',P/'voice-settings'/f'{e.n}-final-{key}.json'


def monitor(e, proof, create):
    wav=e.qa/'listen-24k.wav'
    receipt=e.qa/'listening-source.json'
    count=proof['frames']
    if create:
        require(not wav.exists() and not receipt.exists(),'Inspect earlier listening files')
        cut.ff('-i',e.dest/'captioned.mp4','-map','0:a:0','-af',
               f'aresample={RATE},atrim=end_sample={count*STEP}',
               '-ac','1','-ar',str(RATE),'-c:a','pcm_s16le',wav)
    samples=pcm(wav,count)
    record=dict(aac=sha(e.media/'master.m4a'),file=sha(e.dest/'captioned.mp4'),pcm=sha(wav),
                decoded=sha(e.qa/'decoded.json'),source=sha(Path(__file__)))
    require(record['file']==proof['files']['captioned.mp4'] and record['aac']==e.verify_mix()['aac'],
            'Source changed during readback')
    if create:
        cut.once(receipt,record)
    require(read(receipt)==record,'Changed listening source')
    return record,samples


def slice_pcm(path, packet, count, create):
    if create:
        with path.open('xb') as f, wave.open(f,'wb') as w:
            w.setparams((1,2,RATE,0,'NONE','not compressed'))
            w.writeframes(packet)
    require(pcm(path,count)==packet,'Different mixed cue')
    return sha(path)


def joins(cues,records):
    out=[]
    prev=None
    for i,(c,r) in enumerate(zip(cues,records,strict=True),1):
        db=r['activeDb']
        require(np.isfinite(db) and c['id']==i and r['scene']==f'm{i:03}'
                and r['frames']==[c['start'],c['start']+c['count']], (i,'Readback order'))
        if prev is not None:
            step=round(float(db-prev),3)
            out.append(dict(cue=i,sec=round((c['start']+c['lead'])/60,4),db=step,flag=abs(step)>=3))
        prev=db
    return out


def measure(e, proof, data, create):
    root,_=locations(e)
    levels=e.verify_mix()
    speech,sr=sf.read(e.media/'voice.wav',dtype='float64')
    mixed=np.frombuffer(data,'<i2').astype(np.float64)/32768
    require(sr==RATE and speech.shape==mixed.shape==(proof['frames']*STEP,), 'Mix length')
    corr=compare_speech(mixed,speech,levels['items'])
    clock=spans(e.cues,proof['frames'],proof['audio']['takes'])
    records,readings,review=[],[],[]
    for c,(start,origin,end) in zip(e.cues,clock,strict=True):
        i=c['id']
        scene=f'm{i:03}'
        raw=A/str(e.n)/c['file']
        require(sha(raw)==c['sha256'],(i,'Different raw take'))
        original,rate=sf.read(raw,dtype='float64')
        require(rate==RATE and original.shape==(c['samples'],), (i,'Raw length'))
        rows,flags=windows(i,original,speech,mixed,origin)
        readings.append(dict(id=i,windows=rows))
        review.extend(flags)
        packet=data[2*start:2*end]
        audio=slice_pcm(root/'chunks'/(scene+'-scene.wav'),packet,c['count'],create)
        records.append(dict(scene=scene,audio=audio,frames=[start//STEP,end//STEP],
                            **mix.levels(speech,mixed,start,end)))
    return records,dict(rawTimeBase=RATE,frameMs=400,hopMs=100,readings=readings,review=review,
                        joins=joins(e.cues,records),downmix=corr)


def report(e, record, records, stats):
    root,manifest=locations(e)
    n=len(e.cues)
    script,config=mix.blind(root,range(1,n+1))
    require(read(root/'input.json')==script and read(manifest)==config, 'Non-blind ASR input')
    result=read(root/'mix.asr-review.json')
    require(result['complete'] is True and result['sceneCount']==len(records)==n, 'Incomplete ASR')
    files={name:sha(root/name) for name in ('input.json','mix.asr-review.json')}
    full=[]
    for line,r,summary in zip(e.plan['lines'],records,result['scenes'],strict=True):
        tag=r['scene']
        path=root/'asr'/(tag+'.json')
        require(sha(root/'chunks'/(tag+'-scene.wav'))==r['audio'],'Changed ASR cue')
        full.append(mix.recognition(r,line,summary,read(path)))
        files[path.relative_to(root).as_posix()]=sha(path)
    recheck=read(e.episode.GATE)['mixRecheck']
    review=sorted(set(recheck)|{i for i,r in enumerate(full,1) if not r['same']}
                  |{r['cue'] for r in stats['joins'] if r['flag']}|{row[0] for row in stats['review']})
    return dict(n=e.n,frames=e.timeline['frames'],monitor=record,files=files,records=full,
                manifest=sha(manifest),runner=sha(mix.RUNNER),model=mix.model.name,
                plan=e.h,voice=e.pins['voice'],voiceGate=e.pins['voiceGate'],timing=e.pins['timing'],
                mixRecheck=recheck,listenAgain=review,levels=stats,automatic=True,humanListening=False)


def run(e, proof, check):
    runner(e)
    root,manifest=locations(e)
    audit=root/'audit.json'
    create=not audit.exists()
    if create:
        require(not root.exists() and not manifest.exists(), 'Inspect partial ASR first')
    record,data=monitor(e,proof,create)
    if create:
        (root/'chunks').mkdir(parents=True)
    records,stats=measure(e,proof,data,create)
    if create:
        script,config=mix.blind(root,range(1,len(e.cues)+1))
        cut.once(root/'input.json',script)
        cut.once(manifest,config)
        check()
        runner(e)
        require(not (root/'asr').exists() and not (root/'mix.asr-review.json').exists(),
                'Existing ASR output')
        subprocess.run([sys.executable,'-B','-u','-X','utf8',mix.RUNNER,'--project',P.name,
                        '--manifest',manifest.relative_to(R),'--device','cuda','--model',mix.model],
                       cwd=R,env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
    check()
    runner(e)
    require(monitor(e,proof,False)==(record,data), 'Changed decoded PCM')
    result=report(e,record,records,stats)
    if create:
        cut.once(audit,result)
    require(read(audit)==result,'Changed mixed audio audit')
    return result
