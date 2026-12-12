"""Prepare word-level local reference transcripts. ASR is evidence, not narrative text or approval."""
from series import *
q=read(P/'queue.json')
model=Path('C:/Users/1/.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots/41f01f3fe87f28c78e2fbf8b568835947dd65ed9')
path=Q/'reference'
def wav(k):return path/'chunks'/f'{k}-scene.wav'
def tr(k):return path/'asr'/(k+'.json')
def valid(k):
 try:
  x=read(tr(k))
  return x['scene']==k and x['audio_sha256']==sha(wav(k)) and 'words' in x and 'text' in x
 except (FileNotFoundError,ValueError,KeyError):return False
def run(batch):
 todo=[k for k in batch if not valid(k)]
 if not todo:return
 assert model.is_dir()
 with reserve('asr'):
  todo=[k for k in todo if not valid(k)]
  if not todo:return
  for k in todo:
   f=refs/source(k)['local'];assert sha(f)==q['sources'][k]['combinedSha']
   dst=wav(k);dst.parent.mkdir(exist_ok=True,parents=True)
   tmp=dst.with_suffix('.partial.wav')
   subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-threads','2','-i',f,'-vn','-ac','1','-ar','24000','-c:a','pcm_s16le',tmp],check=True)
   os.replace(tmp,dst)
  key=todo[0]+'-'+todo[-1];manifest=P/'asr-settings.json'
  store(path/'input.json',dict(scenes=[dict(id=k,lines=['']) for k in todo]))
  store(manifest,dict(slug=P.name,paths=dict(script=str(path/'input.json')),tts=dict(outputDir=str(path),filenameStem='read',tailRatioThreshold=.12,tailDecayMsThreshold=70)))
  subprocess.run([sys.executable,'-B','-u','-X','utf8',R/'qwen3-tts/review_project_narration.py','--project',P.name,'--manifest',str(manifest.relative_to(R)),'--model',str(model),'--device','cuda'],env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
  assert all(valid(k) for k in todo)
  print('Reference batch',key,'ok',len(todo),flush=True)
def summary():
 items={}
 for k in codes:
  if valid(k):
   x=read(tr(k))
   items[k]=dict(audio=x['audio_sha256'],asr=sha(tr(k)),words=len(x['words']),characters=len(x['text']))
 store(P/'reference-checkpoint.json',dict(model=model.name,available=len(items),expected=len(codes),referenceTextOnly=True,items=items))
 print('Transcripts',len(items),'of',len(codes),flush=True)
if __name__=='__main__':
 if sys.argv[1:]==['status']:summary()
 else:
  assert len(sys.argv)==3
  lo,hi=map(int,sys.argv[1:]);assert 13<=lo<=hi<=204
  selected=[k for n in range(lo,hi+1) for k in scope[n]['refs']]
  for i in range(0,len(selected),12):
   run(selected[i:i+12]);summary()
