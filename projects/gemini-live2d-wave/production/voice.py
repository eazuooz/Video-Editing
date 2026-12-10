"""Use approved Qwen voice with bounded one-paragraph takes and measured levels."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parents[1];R=P.parents[1];H=P/'production';L=P/'production/local/report-v1'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
script=read(H/'narration.spoken-ko.json');base=read(P/'project.json')
derived={'scenes':[{'id':f"{s['id']}-{j:02}",'title':s['title'],'lines':[line]} for s in script['scenes'] for j,line in enumerate(s['lines'],1)]}
save(H/'narration.paragraphs.json',derived)
base['paths']['script']=(H/'narration.paragraphs.json').relative_to(R).as_posix()
base['tts'].update(renderMode='scene',gpuProfileReason='One short paragraph per scene, batch1, approved 1.7B voice; 8192MiB minimum measured production profile.')
save(H/'tts-manifest.json',base)
sys.path.insert(0,str(R/'qwen3-tts'))
import render_narration as worker
sys.argv=['render_narration.py','--project',P.name,'--manifest',(H/'tts-manifest.json').relative_to(R).as_posix(),'--batch-size','1']
worker.main()
import numpy as np,soundfile as sf
pieces=[];entries=[];levels=[];pos=0;rate0=None
for s in script['scenes']:
 parts=[];local=0
 for j,line in enumerate(s['lines'],1):
  p=worker.CHUNK_DIR/f"{s['id']}-{j:02}-scene.wav";a,sr=sf.read(p,dtype='float32');rate0=rate0 or sr;assert sr==rate0
  n=round(sr*.05);frames=a[:len(a)//n*n].reshape(-1,n);db=20*np.log10(np.maximum(np.sqrt(np.mean(frames**2,axis=1)),1e-10));active=db[db>=db.max()-25];before=float(np.median(active));gain=max(-12,min(12,-22-before));a=a*10**(gain/20)
  if j>1:parts.append(np.zeros(round(.28*sr),np.float32));local+=.28
  entries.append({'scene_id':s['id'],'paragraph':j,'start':pos+local,'end':pos+local+len(a)/sr,'text':line})
  levels.append({'scene':s['id'],'paragraph':j,'medianBeforeDbfs':before,'gainDb':gain,'medianAfterDbfs':before+gain,'peak':float(abs(a).max())});parts.append(a);local+=len(a)/sr
 scene=np.concatenate(parts);sf.write(worker.CHUNK_DIR/f"{s['id']}-scene.wav",scene,sr,subtype='FLOAT');pieces.append(scene);pos+=len(scene)/sr
 if s is not script['scenes'][-1]:pieces.append(np.zeros(round(.28*sr),np.float32));pos+=.28
sf.write(worker.FINAL_WAV,np.concatenate(pieces),rate0,subtype='FLOAT')
save(worker.TIMING_JSON,{'sample_rate':rate0,'duration_seconds':pos,'render_mode':'paragraph-takes-assembled-per-scene','entries':entries})
save(worker.OUTPUT_DIR/'line-levels.json',{'targetMedianDbfs':-22,'lines':levels})
print('Assembled',pos,'seconds from',len(levels),'paragraphs',flush=True)
