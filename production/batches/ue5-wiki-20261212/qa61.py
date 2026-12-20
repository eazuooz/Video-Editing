"""Check the actual 6.1 AAC and picture, including joins and every bilingual cue."""
from pathlib import Path
import os, json, difflib, re, subprocess as sp, sys, hashlib
import numpy as np
import soundfile as sf
from voice import plan, BASE, HERE
from timeline61 import _review,_meter,_best_of_three
from edit61 import digest,read,run,CREATE
from PIL import Image
from io import BytesIO
from tempfile import TemporaryDirectory

D=BASE/'review'/('6.1-wiki-cut' if '--wiki-cut' in sys.argv else '6.1-assembly')
V=D/'6.1.captioned.mp4'
U=D/'6.1.clean.mp4'

def timeline_check(rows,proof,key='6.1',number=30,cue_count=150):
    assert [r['scene'] for r in rows]==list(range(1,number+1))
    assert sum(r['frames'] for r in rows)==proof['frames']
    assert rows[0]['start']==0 and all(x['start']+x['frames']==y['start'] for x,y in zip(rows,rows[1:]))
    def at(s):
        h,m,t,ms=map(int,re.split('[:,]',s))
        return ((h*60+m)*60+t)*1000+ms
    stamps=[]
    for lang in ('ko','en'):
        blocks=(D/f'{key}.{lang}.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
        assert len(blocks)==cue_count
        times=[]
        for i,block in enumerate(blocks,1):
            num,time,sub=block.splitlines()
            assert i==int(num) and sub.strip()
            a,b=map(at,time.split(' --> '))
            assert b>a and (not times or a==times[-1][1])
            times.append((a,b))
        assert times[0][0]==0 and abs(times[-1][1]-proof['frames']*1000/60)<1
        stamps.append(times)
    assert stamps[0]==stamps[1]
    return stamps[0]

def picture(stamps):
    # Decode both files frame-accurately to small luma samples in lockstep.
    def decoder(video):
        return sp.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-i',video,'-an',
            '-filter_threads','1','-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-'],
            stdout=sp.PIPE,creationflags=CREATE)
    decoders=[decoder(v) for v in (V,U)]
    wanted={round((a+b)*.03):i for i,(a,b) in enumerate(stamps,1)}
    samples=[];n=0;blank=[];preview=Image.new('L',(1600,((len(stamps)+4)//5)*45))
    try:
        while True:
            frames=[d.stdout.read(320*180) for d in decoders]
            if not frames[0] or not frames[1]:
                assert not any(frames)
                break
            if n in wanted:
                a,b=[np.frombuffer(f,np.uint8).reshape(180,320).astype('int16') for f in frames]
                diff=np.abs(a-b)
                area=diff[153:174]
                ncue=wanted[n]
                samples.append(dict(cue=ncue,frame=n,changedPixels=int((area>40).sum()),
                              upperDelta=float(diff[:145].mean())))
                preview.paste(Image.fromarray(a[135:].astype('uint8')),(((ncue-1)%5)*320,((ncue-1)//5)*45))
            if np.frombuffer(frames[1],np.uint8).std()<4:blank.append(n)
            n+=1
    finally:
        for d in decoders:d.communicate()
    assert all(d.returncode==0 for d in decoders)
    assert len(samples)==len(stamps) and n==read(D/'verification.json')['frames']
    preview.save(D/'cue-band.png')
    return dict(samples=samples,blankFrames=blank,
                anomalies=[s['cue'] for s in samples if s['changedPixels']<100 or s['upperDelta']>2])

def audio_stream(f):
    return run(['ffmpeg','-v','error','-nostdin','-i',f,'-vn','-acodec','copy','-f','adts','-'])

def mixed(proof,flags=None):
    aa=hashlib.sha256(audio_stream(V)).hexdigest()
    assert aa==hashlib.sha256(audio_stream(U)).hexdigest()
    with TemporaryDirectory(dir=BASE/'temp') as td:
        p=Path(td)/'aac.wav'
        run(['ffmpeg','-v','error','-nostdin','-i',V,'-vn','-ar','48000','-c:a','pcm_f32le',p])
        levels=read(D/'audio-qa.json')['sceneLevels']
        flags=_review(p,levels,_best_of_three() if flags is None else flags)
        info=sf.info(p)
        assert info.channels==2 and abs(info.frames-800*proof['frames'])<2048
        return dict(identicalAacSha256=aa,meter=_meter(V),reviewRanges=flags,scenes=levels)

def transcribe(rows,sha,key='6.1',items=None):
    dest=D/'asr.json'
    if dest.exists() and read(dest)['sourceSha256']==sha and len(read(dest)['items'])==len(rows):return
    cache=Path.home()/'.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots'
    modeldir=next(x.parent for x in cache.glob('*/model.safetensors') if x.stat().st_size>10**9)
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',CUDA_VISIBLE_DEVICES='',
                      TOKENIZERS_PARALLELISM='false')
    import torch
    from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor
    torch.set_num_threads(4);torch.set_num_interop_threads(1)
    model=AutoModelForSpeechSeq2Seq.from_pretrained(modeldir,local_files_only=True,
              use_safetensors=True,dtype=torch.float32,low_cpu_mem_usage=True,attn_implementation='sdpa').eval()
    processor=AutoProcessor.from_pretrained(modeldir,local_files_only=True)
    pcm=np.frombuffer(run(['ffmpeg','-nostdin','-v','error','-i',V,'-vn','-ac','1','-ar','16000','-f','f32le','-']),np.float32)
    result=dict(sourceSha256=sha,model='whisper-large-v3-turbo',input='captioned AAC',
                scope='automatic pronunciation leads only, separate from listening',items=[])
    def norm(s):return re.sub('[^가-힣0-9a-z]+','',s.lower())
    if dest.exists() and read(dest)['sourceSha256']==sha:
        result['items']=read(dest)['items']
    for row,(spoken,_) in zip(rows,plan(key) if items is None else items,strict=True):
        if row['scene']<=len(result['items']):
            assert result['items'][row['scene']-1]['expected']==spoken
            continue
        n=row['scene'];a=row['start'];b=a+row['frames']
        chunk=pcm[round(a*16000/60):round(b*16000/60)].copy()
        features=processor(chunk,sampling_rate=16000,return_tensors='pt',return_attention_mask=True)
        with torch.inference_mode():
            tokens=model.generate(features.input_features,attention_mask=features.attention_mask,language='ko',
                    task='transcribe',max_new_tokens=200,do_sample=False,num_beams=1)
        text=processor.batch_decode(tokens,skip_special_tokens=True)[0].strip()
        ratio=difflib.SequenceMatcher(None,norm(spoken),norm(text),autojunk=False).ratio()
        result['items'].append(dict(scene=n,expected=spoken,recognized=text,ratio=round(ratio,3)))
        tmp=dest.with_suffix('.partial')
        tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
        tmp.replace(dest)
        print(n,round(ratio,3),flush=True)
    assert len(result['items'])==len(rows)

if __name__=='__main__':
    assert os.environ['TEMP'][:2].upper()=='D:'
    proof=read(D/'verification.json')
    if '--wiki-cut' in sys.argv:assert proof.get('isNative') is False
    for fname,entry in proof['files'].items():assert entry['sha256']==digest(D/fname)
    rows=read(D/'timeline.json')
    if '--asr' in sys.argv:
        transcribe(rows,digest(V))
    else:
        times=timeline_check(rows,proof)
        actual=mixed(proof)
        visuals=picture(times)
        result=dict(episode='6.1',sha256=digest(V),audio=actual,video=visuals,
            cueCount=len(times),shortestMs=min(b-a for a,b in times),manualReview='pending')
        (D/'decoded-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
        print(actual['meter'],'subtitle differences',visuals['anomalies'],'blank frames',len(visuals['blankFrames']))
        assert not visuals['blankFrames'] and not visuals['anomalies']
