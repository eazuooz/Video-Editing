import sys,os
from pathlib import Path
X=Path(__file__).resolve().parent
sys.path.insert(0,str(X.parent))
import base
from base import *
V=B.parent/'v2'
W,O,Q,A,G=[V/q for q in ('work','output','review','audio','game')]
for x in W,O,Q,A,G:x.mkdir(exist_ok=True,parents=True)
base.B=V
base.W=W
refs=Path('D:/YamyamProduction/shorts-game-dev-catalog/v1/work')
ref=read(H/'reference-map.json')
def transcribe(path,lines):
 model=Path('C:/Users/1/.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots/41f01f3fe87f28c78e2fbf8b568835947dd65ed9')
 save(path/'all.json',dict(scenes=lines))
 manifest=X/(path.name+'.json')
 save(manifest,dict(slug=P.name,paths=dict(script=str(path/'all.json')),tts=dict(outputDir=str(path),filenameStem='read',tailRatioThreshold=.12,tailDecayMsThreshold=70)))
 subprocess.run([sys.executable,'-u','-X','utf8',R/'qwen3-tts/review_project_narration.py','--project',P.name,'--manifest',str(manifest.relative_to(R)),'--model',str(model),'--device','cuda'],env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
if __name__=='__main__':
 path=Q/'ref-asr'
 with reserve('asr'):
  lines=[]
  for k,r in ref.items():
   f=refs/(r['code']+'.analysis.mp4');assert sha(f)==r['sourceSha']
   target=path/'chunks'/(k+'-scene.wav');target.parent.mkdir(exist_ok=True,parents=True)
   if not target.exists():subprocess.run(['ffmpeg','-v','error','-nostdin','-i',f,'-vn','-ac','1','-ar','24000',target],check=True)
   lines.append(dict(id=k,lines=['']))
  transcribe(path,lines)
