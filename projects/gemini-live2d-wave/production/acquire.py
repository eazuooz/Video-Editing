"""Archive public source evidence; X encodes are research-only, never FHD cut inputs."""
from pathlib import Path
from datetime import datetime, timezone
import requests, json, subprocess, hashlib

ROOT=Path(__file__).resolve().parents[3]
PROJECT=ROOT/'projects/gemini-live2d-wave'
MEDIA=Path('D:/YamyamProduction/gemini-live2d-wave/report-v1')
RAW=MEDIA/'work/sources'
POSTS=[('pengx17','2130716495596626313','supplied'),('zennie17x','2130668115017293972','supplied'),('misakagogogo','2130546112713179347','original-of-supplied-repost'),('de_nier_ai','2130450398960091426','additional'),('kumi0708','2130554834600505825','additional'),('tagamycom','2130659149507883039','additional')]
PAGES={
 'google-announcement':'https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/',
 'google-flow':'https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/',
 'forge-readme':'https://raw.githubusercontent.com/pengx17/live2d-forge/main/README.md',
 'kumi-readme':'https://raw.githubusercontent.com/kumi0708/Live2D-like/main/README.md',
 'kumi-license':'https://raw.githubusercontent.com/kumi0708/Live2D-like/main/LICENSE',
 'forge-license':'https://raw.githubusercontent.com/pengx17/live2d-forge/main/LICENSE',
 'forge-demo':'https://live2d-workflow.pages.dev/stage/',
 'misaka-demo':'https://langcore-live2d-studio.togetherconsider.workers.dev/',
 'kumi-demo':'https://kumi0708.github.io/Live2D-like/',
 'tagamy-demo':'https://tagamy.com/',
}
def save_json(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def get(url):
 r=requests.get(url,timeout=45);r.raise_for_status();return r
def main():
 subprocess.run(['node','scripts/production-storage.cjs',str(RAW)],cwd=ROOT,check=True)
 RAW.mkdir(parents=True,exist_ok=True)
 ledger=[]
 for user,pid,role in POSTS:
  payload=get(f'https://api.fxtwitter.com/{user}/status/{pid}').json()
  save_json(RAW/f'{user}-{pid}.json',payload)
  t=payload.get('tweet',{})
  item={'key':user,'postId':pid,'url':f'https://x.com/{user}/status/{pid}','role':role,'text':t.get('text'),'createdAt':t.get('created_at'),'retrieval':'Public FxTwitter JSON mirror; media publisher retained separately','media':[]}
  for i,m in enumerate(t.get('media',{}).get('all',[])):
   if m.get('type') not in ('video','photo'):continue
   url=m['url'];ext='mp4' if m['type']=='video' else 'jpg'
   p=RAW/f'{user}-{pid}-{i}.{ext}'
   if not p.exists():p.write_bytes(get(url).content)
   probe=None
   if ext=='mp4':
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate:format=duration','-of','json',str(p)],text=True))
   item['media'].append({'path':str(p),'url':url,'publisher':(m.get('publisher') or {}).get('screen_name',user),'probe':probe,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'productionUse':False,'reason':'User selected direct native FHD recordings only; keep X encode as research archive.'})
  ledger.append(item);print(user,len(item['media']),flush=True)
 pages=[]
 for key,url in PAGES.items():
  try:
   r=get(url);p=RAW/(key+('.md' if 'readme' in key else '.txt' if 'license' in key else '.html'));p.write_bytes(r.content)
   pages.append({'key':key,'url':url,'path':str(p),'httpStatus':r.status_code,'sha256':hashlib.sha256(r.content).hexdigest()})
  except requests.RequestException as e:
   pages.append({'key':key,'url':url,'status':'unavailable','detail':str(e)})
 save_json(PROJECT/'sources/ledger.json',{'checkedAt':datetime.now(timezone.utc).isoformat(),'posts':ledger,'pages':pages,'currentModelName':'Nano Banana 3','modelEvidence':PAGES['google-announcement'],'requestedGemini3LabelCorrected':True,'sourceVideoPolicy':'Direct 1920x1080 demo captures only. Archived X videos excluded. No claims of live face tracking from mouse controls.'})
if __name__=='__main__':main()
