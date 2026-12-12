from take import *
import shutil
corrections={'01-08':('이제 빨간 자리엔 숫자 삼만 적으면 돼요.','Every red pixel now holds the number three.'),
'01-11':('그럼 빨간 칸만 파랑으로 바꿔 볼까요?','What if we turn just the red slot blue?'),
'04-10':('노란빛이 먼저 켜지지만, 아직은 안전해요.','The yellow warning comes on, but we are still safe.')}
def repair():
 sys.path.insert(0,str(R/'qwen3-tts'))
 import render_narration as e
 cfg=read(A/'id.json');assert sha(e.REFERENCE)==cfg['reference'] and sha(e.REFERENCE_TEXT_PATH)==cfg['referenceText']
 folder=A/'clarity';folder.mkdir(exist_ok=True)
 items=[e.RenderItem(key,ko,folder/f'{key}.wav') for key,(ko,en) in corrections.items() if not (folder/f'{key}.wav').exists()]
 if items:
  e.CHUNK_DIR=folder;e.OUTPUT_DIR=folder;e.MAX_RENDER_ATTEMPTS=2;e.MAX_NEW_TOKENS=4096
  with reserve('clarity'):
   e.load_tts_dependencies()
   total=e.torch.cuda.get_device_properties(0).total_memory
   e.torch.cuda.set_per_process_memory_fraction(min(1.0,7168*1024*1024/total),0)
   e.render_chunks(items,batch_size=1)
 save(H/'clarity.json',dict(reason='Heard a count in place of an index, and an ambiguous locative ending on the floor warning.',takes={key:dict(ko=v[0],en=v[1],wav=approved.pcm(folder/f'{key}.wav')) for key,v in corrections.items()}))
def select():
 doc=read(H/'clarity.json')
 script=read(H/'script.json')
 for k in ('01','04'):
  for i,c in enumerate(episodes[k]['cues']):
   key=c['key']
   if key in corrections:
    v=doc['takes'][key]
    assert sha(A/'clarity'/f'{key}.wav')==v['wav']['sha256']
    c.update(ko=v['ko'],en=v['en'],subdir='clarity')
    script['scenes'][int(k)-1]['lines'][i]=c['ko']
  prepare(k)
 save(H/'script.json',script)
if __name__=='__main__':
 if sys.argv[1]=='render':repair()
 else:select()
