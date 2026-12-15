"""Alternate full readings for a clipped final syllable in cue 26. Keep the original intact."""
from narrate import *
def record():
 x,h=locked(74)
 assert h=='e75f874aee3f4481ff09b44b7d2d9f09f2f6b9aeee655f590964e58bb2bcba89'
 assert sha(proofpath(74,h))=='eb1b178190d15d090ebde61b631b71e78be0f84c70d90829dd0ca8602fda28c9'
 v=verify(74,h)
 dest=A/'074'
 line=x['lines'][25]
 assert line['id']==26 and line['ko']=='판이 두 변을 지나가니까,'
 key=sha(Path(__file__))[:12]
 task=Q/'074'/('alternate26-'+key+'.json')
 assert not task.exists() and not (P/'delivery/074.json').exists()
 sys.path.insert(0,str(R/'qwen3-tts'))
 import render_narration as e
 pins=read(approved.APPROVED)['inputs']
 cfg=dict(engine=sha(Path(e.__file__)),model=e.MODEL_DIR.name,reference=sha(e.REFERENCE),referenceText=sha(e.REFERENCE_TEXT_PATH))
 assert cfg['reference']==pins['reference'] and cfg['referenceText']==pins['referenceText']
 assert cfg=={a:v for a,v in read(prev/'voice.json')['config'].items() if a!='lines'}
 cfg.update(batchSize=1,maxAttempts=2,maxNewTokens=4096)
 e.CHUNK_DIR=e.OUTPUT_DIR=dest;e.MAX_RENDER_ATTEMPTS=2;e.MAX_NEW_TOKENS=4096
 props=dest/'profile.json'
 assert not props.exists() or read(props)==cfg
 assert cfg==read(props)==v['profile']
 items=[]
 for j in range(1,5):
  name=f"074-026-{key}-full{j}"
  items.append(e.RenderItem(name,line['ko'],dest/(name+'.wav')))
 with reserve('narration'):
  assert sha(planpath(74))==h and not task.exists()
  missing=[i for i in items if not i.path.exists()]
  for i in items:
   if i.path.exists():approved.pcm(i.path)
  if missing:
   e.load_tts_dependencies()
   total=e.torch.cuda.get_device_properties(0).total_memory
   e.torch.cuda.set_per_process_memory_fraction(min(1.0,7168*1024*1024/total),0)
   e.render_chunks(missing,batch_size=1)
  options=[approved.pcm(i.path)for i in items]
  assert len({z['sha256']for z in options+[v['items'][25]]})==5
  assert v==verify(74,h)
  store(task,dict(plan=h,prior=sha(proofpath(74,h)),old=v['items'][25],text=line['ko'],profile=cfg,options=options,selected=False))
  print(task.name,sha(task),[r['samples']for r in options])
if __name__=='__main__':record()
