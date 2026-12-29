"""How much of the Korean voice is left in the beds: loudness while the voice spoke (video, bed) and what speech recognition still reads there.
usage: bedcheck.py -> work/bedcheck.json. The recognition takes its turn on the shared graphics card."""
import json,re,sys
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0,'D:/Github/VideoEditing/production/batches/dub-tracks-20261226'); from dub_voice import Lease
O=Path('E:/YamyamProduction/dub-tracks/shorts50'); SR=48000
db=lambda x:round(float(20*np.log10(np.sqrt(np.mean(np.square(x)))+1e-9)),1); key=lambda t:re.sub(r'[\W_]+','',t)
rows=[]; clips=[]
for f in sorted((O/'src').glob('s*.json')):
    s=json.load(open(f,encoding='utf8')); a,_=sf.read(O/f"beds/{s['id']}.master.wav",dtype='float32'); b,_=sf.read(O/f"beds/{s['id']}.bed.wav",dtype='float32')
    for k,u in enumerate(s['units']):
        i,j=int(u['start']*SR),int(u['end']*SR); x,y=a[i:j].mean(1),b[i:j].mean(1)
        if len(y)<SR//5: continue
        rows.append(dict(e=s['episode'],k=k,ko=u['ko'],video=db(x),bed=db(y))); clips.append(y)
import torch,librosa
from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor
clips=[librosa.resample(c,orig_sr=SR,target_sr=16000) for c in clips]; clips=[c/(np.abs(c).max()+1e-6)*.5 for c in clips]
with Lease('dub-tracks',7200):
    mid='openai/whisper-large-v3-turbo'; m=AutoModelForSpeechSeq2Seq.from_pretrained(mid,dtype=torch.float16,low_cpu_mem_usage=True).to('cuda:0'); pr=AutoProcessor.from_pretrained(mid)
    for q in range(0,len(clips),16):
        f=pr(clips[q:q+16],sampling_rate=16000,return_tensors='pt',return_attention_mask=True)
        with torch.no_grad(): o=m.generate(f.input_features.to('cuda:0',torch.float16),attention_mask=f.attention_mask.to('cuda:0'),language='korean',task='transcribe',max_new_tokens=120)
        for r,t in zip(rows[q:],pr.batch_decode(o,skip_special_tokens=True)): r['left']=t.strip(); r['same']=round(SequenceMatcher(None,key(r['ko']),key(t)).ratio(),2)
    del m; torch.cuda.empty_cache()
json.dump(rows,open(O/'work/bedcheck.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
print(len(rows),'lines; still readable (same>=.5):',sum(r['same']>=.5 for r in rows)); E={}
for r in rows: E.setdefault(r['e'],[]).append(r)
for e,q in E.items(): print(e,len(q),'video',round(np.mean([r['video'] for r in q]),1),'bed',round(np.mean([r['bed'] for r in q]),1),'readable',sum(r['same']>=.5 for r in q))
