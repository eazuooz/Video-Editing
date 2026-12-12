"""Render only missing KO lines from a locked, source-checked plan. Preserve accepted v3 voice inputs."""
from decisions import *
def locked(n):
 x=read(planpath(n));check(n,x,inventory(),True)
 for key in scope[n]['refs']:
  baseline=read(P/'queue.json')['sources'][key]
  proof=read(P/'reference-checkpoint.json')['items'][key]
  assert sha(Q/'reference/asr'/(key+'.json'))==proof['asr']
  assert sha(refs/source(key)['local'])==baseline['combinedSha']
  assert sha(Q/'reference/chunks'/(key+'-scene.wav'))==proof['audio']
 pilot=read(Q/f'{n:03}'/'pilot.json')
 for rec in pilot['experiments'].values():
  root=Q/f'{n:03}'
  raw=read(root/rec['capture']['path'])
  if rec['engine']=='Unity' and 'inputs' in raw:
   for name,h in raw['inputs']['assets'].items():assert sha(R/name)==h
   assert all(sha(Path(raw['capture'])/f)==h for f,h in read(root/rec['diagnostics']['path'])['frames'].items())
 return x,sha(planpath(n))
def proofpath(n,h):return Q/f'{n:03}'/('voice-'+h+'.json')
def verify(n,h):
 doc=read(proofpath(n,h));x=read(planpath(n))
 assert doc['planSha']==h==sha(planpath(n)) and doc['n']==n
 for l,i in zip(x['lines'],doc['items'],strict=True):
  assert l['id']==i['id'] and hashlib.sha256(l['ko'].encode()).hexdigest()==i['textSha']
  f=A/f'{n:03}'/i['file']
  assert f.resolve().is_relative_to(A.resolve()) and all(i[k]==v for k,v in approved.pcm(f).items())
 return doc
def run(n):
 x,h=locked(n);k=f'{n:03}';dest=A/k;proof=proofpath(n,h)
 if proof.is_file():
  print('Verified existing takes',len(verify(n,h)['items']));return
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
 seen=[];items=[]
 for line in x['lines']:
  digest=hashlib.sha256(line['ko'].encode()).hexdigest()
  name=f"{k}-{line['id']:03}-{digest[:18]}"
  items.append(e.RenderItem(name,line['ko'],dest/(name+'.wav')))
  seen.append(dict(id=line['id'],shot=line['shot'],textSha=digest))
 with reserve('narration'):
  assert sha(planpath(n))==h and not proof.exists()
  store(props,cfg)
  missing=[i for i in items if not i.path.exists()]
  for i in items:
   if i.path.exists():approved.pcm(i.path)
  if missing:
   e.load_tts_dependencies()
   total=e.torch.cuda.get_device_properties(0).total_memory
   e.torch.cuda.set_per_process_memory_fraction(min(1.0,7168*1024*1024/total),0)
   e.render_chunks(missing,batch_size=1)
  result=[dict(**s,**approved.pcm(i.path)) for s,i in zip(seen,items,strict=True)]
  assert h==sha(planpath(n))
  store(proof,dict(n=n,planSha=h,profile=cfg,items=result,samples=sum(r['samples'] for r in result),asrChecked=False,listened=False,approved=False))
 print('Raw voice ready',k,len(verify(n,h)['items']),sha(proof))
if __name__=='__main__':
 assert len(sys.argv)==2 and int(sys.argv[1]) in scope
 run(int(sys.argv[1]))
