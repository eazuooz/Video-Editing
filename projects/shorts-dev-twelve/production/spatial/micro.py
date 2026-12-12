from build3 import *
rows=[l.split('|') for l in (Z/'micro.txt').read_text('utf8').splitlines()]
fixes=[dict(key=key+'-micro',was=key,prior=int(ver),ko=ko,en=en) for key,ver,ko,en in rows]
if __name__=='__main__':
 while (W/'worker.json').exists():time.sleep(5)
 assert (V/'review/ref-asr/read.asr-review.json').exists()
 sys.path.insert(0,str(R/'qwen3-tts'))
 import render_narration as e
 pins=read(approved.APPROVED)['inputs']
 assert sha(e.REFERENCE)==pins['reference'] and sha(e.REFERENCE_TEXT_PATH)==pins['referenceText']
 e.CHUNK_DIR=A;e.OUTPUT_DIR=A;e.MAX_RENDER_ATTEMPTS=2;e.MAX_NEW_TOKENS=4096
 cues=fixes
 items=[e.RenderItem(c['key'],c['ko'],A/(c['key']+'.wav')) for c in cues]
 cfg=dict(lines=sha(Z/'micro.txt'),engine=sha(Path(e.__file__)),model=e.MODEL_DIR.name,reference=pins['reference'],referenceText=pins['referenceText'])
 assert not (A/'micro-id.json').exists() or read(A/'micro-id.json')==cfg
 save(A/'micro-id.json',cfg)
 missing=[v for v in items if not v.path.exists()]
 if missing:
  with reserve('narration'):
   e.load_tts_dependencies()
   total=e.torch.cuda.get_device_properties(0).total_memory
   e.torch.cuda.set_per_process_memory_fraction(min(1.0,7168*1024*1024/total),0)
   e.render_chunks(missing,batch_size=1)
 save(Z/'micro-voice.json',dict(config=cfg,items=[approved.pcm(it.path) for it in items]))
 print('done',len(items))
