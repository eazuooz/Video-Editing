"""Use the shared channel voice with a CPU-only path for live streams."""
import os, sys,json,subprocess,time
from pathlib import Path
src=Path(__file__).resolve().parent
root=src.parents[2]
work=src/'local/tutorial'
os.chdir(root)
sys.path.insert(0,str(root/'voxcpm-tts'))
import channel_voice as ch
d=work/('measurement' if 'measure' in sys.argv else 'alternate' if 'alternate' in sys.argv else 'voice')
d.mkdir(exist_ok=True)
lines=[]
for i,s in enumerate((src/'story.txt').read_text(encoding='utf8').splitlines(),1):
 name,ko,en=s.split('|')
 spoken=ko.replace('AI','에이아이').replace('HTML','에이치 티 엠 엘').replace('영 점 삼이 초','영점 삼이 초')
 lines.append(dict(id=f'{i:02}',text=spoken))
(work/'lines.json').write_text(json.dumps(lines,ensure_ascii=False,indent=1),encoding='utf8')
if 'cpu' in sys.argv:
 os.environ.update(CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OMP_WAIT_POLICY='PASSIVE',KMP_BLOCKTIME='0')
 import torch,soundfile as sf
 torch.set_num_threads(2)
 assert not torch.cuda.is_available()
 from voxcpm import VoxCPM
 load_model=VoxCPM.from_pretrained
 VoxCPM.from_pretrained=staticmethod(lambda *a,**kw:load_model(*a,device='cpu',**kw))
 if 'alternate' in sys.argv:
  lines=[lines[i-1] for i in (25,24,33,4)]
 if 'measure' in sys.argv:
  lines=[dict(id='11',text=lines[10]['text'].replace('잴 수','젤 수'))]
 voice=ch.Voice()
 for item in (reversed(lines) if 'reverse' in sys.argv else lines):
  if (work/'cpu.stop').exists():break
  path=d/(item['id']+'.wav')
  if path.exists():
   if 'reverse' in sys.argv and 'redo' not in sys.argv:break
   continue
  t=time.time()
  sound=voice.say(item['text'],seed=3 if 'measure' in sys.argv else 2 if 'alternate' in sys.argv else 1)
  candidate=d/('new-'+item['id']+'.wav')
  sf.write(candidate,sound,voice.sr)
  if not path.exists():candidate.replace(path)
  else:candidate.unlink()
  print(path.name,len(sound)/voice.sr,time.time()-t,flush=True)
elif 'gpu' in sys.argv:
 subprocess.run([sys.executable,'voxcpm-tts/channel_voice.py',str(work/'lines.json'),str(d),'--project','honey-greenhouse',*sys.argv[2:]],check=True)
