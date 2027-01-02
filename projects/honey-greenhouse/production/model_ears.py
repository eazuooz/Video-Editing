"""Check complete groups as CPU voice takes arrive. Recheck final audio by digest."""
import hashlib,difflib,re,os,sys,time
import numpy as np
import model_build as b
from model_build import W, E, e, sp
import model_voice as s

def groups(rows):
    start=0
    for i,r in enumerate(rows):
        if i>start and (i-start>=4 or r['first']+r['count']-rows[start]['first']>28*60):
            yield rows[start:i]
            start=i
    if len(rows)>start:yield rows[start:]

def transcriber():
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',KMP_BLOCKTIME='0',OMP_WAIT_POLICY='PASSIVE')
    import torch
    from transformers import pipeline
    torch.set_num_threads(2)
    hub=b.Path.home()/'.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots'
    engine=pipeline('automatic-speech-recognition',model=str(next(hub.glob('*/model.safetensors')).parent),device=-1,dtype=torch.float32)
    def decode(chunk):
        return engine(dict(raw=chunk.copy(),sampling_rate=16000),generate_kwargs=dict(language='ko',task='transcribe',num_beams=1),return_timestamps=False)['text'].strip()
    return decode
def resample(path):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(path),'-vn','-ar','16000','-ac','1','-f','f32le','pipe:1']),np.float32)
def pack(rows):
    # Match the PCM24 narration exactly. Three frames of prefix keep FIR phase and
    # the zero-padded inter-sentence gap; the final recording is independently verified.
    first=rows[0]['first']; offset=max(0,(first//3-1)*3)
    end=rows[-1]['first']+rows[-1]['count']
    pcm=np.zeros((end-offset+3)*800,dtype=np.float32)
    for r in rows:
        voice,sr=e.sf.read(b.voices[r['key']],dtype='float32')
        assert sr==48000
        start=round(r['start']*sr)-offset*800
        pcm[start:start+len(voice)]=voice
    path=W/'asr-window.wav'
    e.sf.write(path,pcm,48000,subtype='PCM_24')
    out=resample(path)
    return out[(first-offset)*800//3:(end-offset)*800//3]
def check(decode,tag,items,signal=None):
    path=E/f'words-{tag}.json'
    results=e.read(path) if path.exists() else {}
    def key(s):return re.sub('[^가-힣0-9a-z]','',s.lower())
    count=0
    for group in items:
        begin=group[0]['first'];end=group[-1]['first']+group[-1]['count']
        k=str(group[0]['i']-1)
        ref=' '.join(s.spoken(b.narration[r['key']]) for r in group)
        clip=signal[begin*800//3:end*800//3] if signal is not None else pack(group)
        digest=hashlib.sha256(clip.tobytes()).hexdigest()
        old=results.get(k,{})
        if old.get('sha256')==digest and old.get('ref')==ref:continue
        text=decode(clip)
        ratio=difflib.SequenceMatcher(None,key(ref),key(text)).ratio()
        results[k]=dict(sha256=digest,ref=ref,heard=text,ratio=ratio)
        count+=1;print(tag,int(k)+1,round(ratio,3),text if ratio<.91 else '',flush=True)
        e.save(path,results)
    return count
def early(decode):
    start=0
    while True:
        allrows=b.rows(True)
        available=[]
        for row in allrows:
            if not b.voices[row['key']].is_file():break
            if row['key'] in b.new and b.picture(row['key'])[1]!=row['count']:break
            available.append(row)
        complete=len(available)==len(allrows)
        ready=list(groups(available))
        if not complete:ready=ready[:-1]
        if len(ready)>start:
            check(decode,'voice',ready[start:])
            start=len(ready)
        if complete:return
        time.sleep(12)

def confirm(decode,preflight=False):
    items=list(groups(e.read(E/'timing.json')['rows']))
    movie=E/('clean.mp4' if preflight else 'captioned.mp4')
    for tag,path in [('voice',E/'narration.wav'),('mix',movie)]:
        if preflight and tag=='voice':continue
        if tag=='mix' and not preflight:
            assert e.sha(path)==e.read(E/'checks.json')['captioned']['sha256']
        changed=check(decode,tag,items,resample(path))
        diagnostics=e.read(E/f'words-{tag}.json')
        assert {str(g[0]['i']-1) for g in items}==set(diagnostics)
        print(tag,len(items),'groups',changed,'new',min(d['ratio'] for d in diagnostics.values()),flush=True)
if __name__=='__main__':
    engine=transcriber()
    if 'early' in sys.argv:early(engine)
    elif 'preflight' in sys.argv:
        confirm(engine,True)
        while not (E/'checks.json').is_file():time.sleep(5)
        confirm(engine)
    else:confirm(engine)
