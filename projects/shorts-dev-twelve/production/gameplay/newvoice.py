from common import *
extra={}
for line in (X/'add.txt').read_text('utf8').splitlines():
 if line.startswith('#'):
  k,g,*labels=line[1:].split('|')
  extra[k]=dict(game=g,tags=labels,cues=[])
 elif line:
  ko,en=line.split('|');c=extra[k]['cues']
  c.append(dict(ko=ko,en=en,key=f'{k}-{len(c):02d}'))
assert list(extra)==list(episodes)
if __name__=='__main__':
 while (W/'worker.json').exists():time.sleep(5)
 assert (Q/'ref-asr/read.asr-review.json').exists()
 sys.path.insert(0,str(R/'qwen3-tts'))
 import render_narration as e
 pins=read(approved.APPROVED)['inputs']
 assert sha(e.REFERENCE)==pins['reference'] and sha(e.REFERENCE_TEXT_PATH)==pins['referenceText']
 e.CHUNK_DIR=A;e.OUTPUT_DIR=A;e.MAX_RENDER_ATTEMPTS=2;e.MAX_NEW_TOKENS=4096
 cues=[c for ep in extra.values() for c in ep['cues']]
 items=[e.RenderItem(c['key'],c['ko'],A/(c['key']+'.wav')) for c in cues]
 cfg=dict(lines=sha(X/'add.txt'),engine=sha(Path(e.__file__)),model=e.MODEL_DIR.name,reference=pins['reference'],referenceText=pins['referenceText'])
 assert not (A/'id.json').exists() or read(A/'id.json')==cfg
 save(A/'id.json',cfg)
 missing=[v for v in items if not v.path.exists()]
 if missing:
  with reserve('narration'):
   e.load_tts_dependencies()
   total=e.torch.cuda.get_device_properties(0).total_memory
   e.torch.cuda.set_per_process_memory_fraction(min(1.0,7168*1024*1024/total),0)
   e.render_chunks(missing,batch_size=1)
 save(X/'voice.json',dict(config=cfg,items=[approved.pcm(it.path) for it in items]))
 print('done',len(items))
