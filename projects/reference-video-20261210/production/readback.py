"""Word-timed readback of final normalized narration; run after the TTS GPU slot."""
from pathlib import Path
import argparse,hashlib,json,os
os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
P=Path(__file__).resolve().parents[1];R=P.parents[1];W=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1');V=W/'voice'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--device',choices=['cuda','cpu'],default='cuda');ap.add_argument('--final',type=Path);ap.add_argument('--partial',action='store_true');ap.add_argument('--inspect-game',action='store_true');a=ap.parse_args()
 if a.partial:
  assert a.device=='cpu'and not a.final,'Partial readback may use CPU only while TTS owns the GPU'
  import numpy as np,soundfile as sf
  raw=P/'production/local/audio-v1';ledger=json.loads((raw/'input-ledger.json').read_text('utf8'));(V/'chunks').mkdir(parents=True,exist_ok=True)
  for sid,entry in ledger['takes'].items():
   source=raw/'chunks'/(sid+'-scene.wav');assert sha(source)==entry['audioSha256'];audio,sr=sf.read(source,dtype='float32');n=round(sr*.05);frames=audio[:len(audio)//n*n].reshape(-1,n);db=20*np.log10(np.maximum(np.sqrt(np.mean(frames*frames,axis=1)),1e-10));active=db[db>db.max()-25];gain=max(-12,min(12,-22-float(np.median(active))));audio*=10**(gain/20)
   sf.write(V/'chunks'/(sid+'-scene.wav'),audio,sr,subtype='FLOAT')
 else:assert (V/'narration-receipt.json').exists(),'TTS assembly has not completed'
 files=[a.final]if a.final else sorted((V/'chunks').glob('R*-scene.wav'))
 assert a.final or a.partial or len(files)==33
 if a.inspect_game:files.append(W/'tlou-source-audio.wav')
 import torch
 from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor,pipeline
 torch.set_num_threads(2);torch.set_num_interop_threads(1);dtype=torch.float16 if a.device=='cuda'else torch.float32
 modelpath=R/'qwen3-tts/models/whisper-large-v3-turbo'
 if not modelpath.exists():
  from huggingface_hub import snapshot_download
  modelpath=Path(snapshot_download('openai/whisper-large-v3-turbo',local_files_only=True))
 model=AutoModelForSpeechSeq2Seq.from_pretrained(str(modelpath),dtype=dtype,low_cpu_mem_usage=True,use_safetensors=True,attn_implementation='eager',local_files_only=True).to(a.device)
 proc=AutoProcessor.from_pretrained(str(modelpath),local_files_only=True)
 recognize=pipeline('automatic-speech-recognition',model=model,tokenizer=proc.tokenizer,feature_extractor=proc.feature_extractor,dtype=dtype,device=a.device)
 for p in files:
  game=p.name=='tlou-source-audio.wav'
  out=V/'asr'/('source-game.json' if game else 'final-mix.json'if a.final else p.stem.replace('-scene','')+'.json');digest=sha(p)
  if out.exists() and json.loads(out.read_text('utf8')).get('audio_sha256')==digest:continue
  kwargs={'language':'english' if game else 'korean','task':'transcribe'}
  if game:kwargs.update(compression_ratio_threshold=1.35,logprob_threshold=-1.0,no_speech_threshold=.5,temperature=0.0)
  result=recognize(str(p),generate_kwargs=kwargs,return_timestamps='word',batch_size=1)
  assert sha(p)==digest and (game or result.get('chunks'))
  save(out,{'audio_sha256':digest,'words':result['chunks'],'text':result['text'].strip(),'model':'openai/whisper-large-v3-turbo','device':a.device,'humanListened':False})
  print(p.name,result['text'].strip(),flush=True)
 print('Readback complete',len(files),flush=True)
if __name__=='__main__':main()
