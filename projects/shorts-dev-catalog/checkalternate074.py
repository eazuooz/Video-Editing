"""Blind check of new endings on the alternate complete sentence."""
from speech_review import *
def review():
 n=74;k='074'
 x,h=locked(n)
 vp=Q/k/'alternate26-0d4f7a6b22d4.json'
 doc=read(vp);pin=sha(vp)
 assert doc['prior']==sha(proofpath(n,h))=='eb1b178190d15d090ebde61b631b71e78be0f84c70d90829dd0ca8602fda28c9'
 assert doc['plan']==h and doc['text']==x['lines'][25]['ko'] and sha(P/'alternate074.py').startswith('0d4f7a6b22d4')
 items=[dict(id=j+1,**v)for j,v in enumerate(doc['options'])]
 root=Q/k/('blind-'+pin[:20])
 root.mkdir(exist_ok=True)
 script=root/'input.json';chunks=root/'chunks';manifest=P/'voice-settings'/(k+'-'+pin[:20]+'.json')
 pairs=[('c'+str(i['id']).zfill(3),i) for i in items]
 store(script,dict(scenes=[dict(id=c,lines=['']) for c,_ in pairs]))
 store(manifest,dict(slug=P.name,paths=dict(script=script.as_posix()),tts=dict(outputDir=root.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70)))
 chunks.mkdir(exist_ok=True)
 for c,i in pairs:
  file=chunks/(c+'-scene.wav')
  if not file.exists():
   with file.open('xb') as dst:dst.write((A/k/i['file']).read_bytes())
  assert sha(file)==i['sha256']
  cache=root/'asr'/(c+'.json')
  if cache.exists():assert read(cache)['audio_sha256']==i['sha256']
 runner=R/'qwen3-tts/review_project_narration.py'
 report=root/'voice.asr-review.json'
 if not report.exists():
  assert model.is_dir()
  with reserve('asr'):
   assert sha(vp)==pin and sha(planpath(n))==h and not report.exists()
   subprocess.run([sys.executable,'-B','-u','-X','utf8',runner,'--project',P.name,'--manifest',manifest.relative_to(R),'--device','cuda','--model',model],
     env=dict(os.environ,HF_HUB_OFFLINE='1'),check=True)
 r=read(report);out=[];files={f.name:sha(f) for f in [script,report]}
 assert r['complete'] and r['sceneCount']==len(pairs)
 for (c,i),v,l in zip(pairs,r['scenes'],[x['lines'][25]]*len(items),strict=True):
  f=root/'asr'/(c+'.json');raw=read(f)
  assert v['scene']==c==raw['scene'] and raw['audio_sha256']==v['audio_sha256']==i['sha256']
  files[f.relative_to(root).as_posix()]=sha(f)
  e=flags(A/k/i['file'],raw)
  print(c,i['samples'],raw['text'],[w['timestamp']for w in raw['words']],e,flush=True)
  out.append(dict(**i,words=raw['words'],recognized=raw['text'],normalizedMatch=clean(raw['text'])==clean(l['ko']),checks=e))
 store(root/'audit.json',dict(files=files,voice=pin,options=out,plan=h,driver=sha(Path(__file__))))
 print(root,sha(root/'audit.json'))
if __name__=='__main__':review()
