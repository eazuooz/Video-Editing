"""One complete sequential readback, bounded to paragraph-sized audio windows.

The full current audio is covered, including joins and bookends. This avoids
retaining nine minutes of eager-attention word-alignment tensors at once.
"""
from pathlib import Path
import gc,hashlib,json,subprocess,sys
import numpy as np
import torch
from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor,pipeline
R=Path(__file__).resolve().parents[3];P=R/'projects/indie-publishing-trap';L=P/'production/local';Q=L/'qa'
mode=sys.argv[1];assert mode in ['source','final'];shift=0 if mode=='source' else 2
audio=L/('narration/indie-publishing-trap.wav' if mode=='source' else 'edit/final-mix.m4a')
digest=hashlib.sha256(audio.read_bytes()).hexdigest();timing=json.loads((L/'narration/indie-publishing-trap.timing.json').read_text(encoding='utf-8'))
samples=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(audio),'-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype='<f4').copy()
boundaries=[0]+[(a['end']+b['start'])/2+shift for a,b in zip(timing['entries'],timing['entries'][1:])]+[len(samples)/16000]
# Split only unusually long paragraphs to keep Whisper's input bounded.
import math
original=boundaries;boundaries=[0]
for a,b in zip(original,original[1:]):
 n=max(1,math.ceil((b-a)/27));boundaries.extend(a+(b-a)*i/n for i in range(1,n+1))
assert max(b-a for a,b in zip(boundaries,boundaries[1:]))<28
local_model=R/'qwen3-tts/models/whisper-large-v3-turbo'
model_id=str(local_model) if (local_model/'model.safetensors').exists() else 'openai/whisper-large-v3-turbo';torch.set_num_threads(2)
model=AutoModelForSpeechSeq2Seq.from_pretrained(str(model_id),dtype=torch.float16,low_cpu_mem_usage=True,use_safetensors=True,attn_implementation='eager').to('cuda:0')
processor=AutoProcessor.from_pretrained(str(model_id));transcriber=pipeline('automatic-speech-recognition',model=model,tokenizer=processor.tokenizer,feature_extractor=processor.feature_extractor,dtype=torch.float16,device='cuda:0')
cache=Q/(mode+'-asr-parts');cache.mkdir(exist_ok=True);chunks=[];texts=[]
for i,(start,end) in enumerate(zip(boundaries,boundaries[1:]),1):
 path=cache/f'{i:02}.json';sig={'audioSha256':digest,'start':start,'end':end,'model':str(model_id)}
 if path.exists():
  stored=json.loads(path.read_text(encoding='utf-8'));assert stored['inputs']==sig;result=stored['result']
 else:
  excerpt=samples[round(start*16000):round(end*16000)]
  result=transcriber({'array':excerpt,'sampling_rate':16000},generate_kwargs={'language':'korean','task':'transcribe','max_new_tokens':440},return_timestamps='word')
  path.write_text(json.dumps({'inputs':sig,'result':result},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 texts.append(result['text'].strip())
 for w in result.get('chunks',[]):chunks.append({'text':w['text'],'timestamp':[None if x is None else round(x+start,6) for x in w['timestamp']]})
 print(f'{mode} whole readback {i}/{len(boundaries)-1}: {start:.2f}–{end:.2f}',flush=True);gc.collect();torch.cuda.empty_cache()
text=' '.join(texts);(Q/f'{mode}-asr.txt').write_text(text+'\n',encoding='utf-8')
(Q/f'{mode}-asr.timestamps.json').write_text(json.dumps({'audio_sha256':digest,'audio':str(audio),'model':str(model_id),'language':'korean','timestampMode':'word','wholeAudioCoverage':[0,len(samples)/16000],'processing':'single complete sequential paragraph-bounded pass; no gaps','boundaries':boundaries,'text':text,'chunks':chunks},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Completed whole',mode,'readback',flush=True)
