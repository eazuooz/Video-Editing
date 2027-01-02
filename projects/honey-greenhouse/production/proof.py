"""Targeted proof sheets and CPU transcription of both soundtracks. Preserve take time stamps."""
from edit import *
import difflib,re
def check_words():
 os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',KMP_BLOCKTIME='0')
 import torch
 from transformers import pipeline
 torch.set_num_threads(3)
 f=next(s.parent for s in (Path.home()/'.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots').glob('*/model.safetensors'))
 asr=pipeline('automatic-speech-recognition',model=str(f),device=-1,torch_dtype=torch.float32)
 rows=read(E/'timing.json')['rows']
 spoken=read(V/'lines.json')
 def key(s):return re.sub('[^가-힣0-9a-z]','',s.lower())
 for tag,path in [('voice',E/'narration.wav'),('mix',E/'captioned.mp4')]:
  pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','16000','-ac','1','-f','f32le','pipe:1']),np.float32)
  tmp=E/f'words-{tag}.json'
  result=read(tmp) if tmp.is_file() else {}
  for j in range(0,len(rows),3):
   group=rows[j:j+3]
   start=int(group[0]['first']*16000/60)
   end=int((group[-1]['first']+group[-1]['count'])*16000/60) if j+3<len(rows) else len(pcm)
   chunk=pcm[start:end];digest=hashlib.sha256(chunk.tobytes()).hexdigest()
   if result.get(str(j),{}).get('sha256')==digest:continue
   expected=' '.join(s['text'] for s in spoken[j:j+3])
   heard=asr(dict(raw=chunk.copy(),sampling_rate=16000),generate_kwargs=dict(language='ko',task='transcribe'),return_timestamps=True)['text'].strip()
   ratio=difflib.SequenceMatcher(None,key(expected),key(heard)).ratio()
   result[str(j)]=dict(sha256=digest,ref=expected,heard=heard,ratio=ratio)
   print(tag,j+1,round(ratio,3),heard if ratio<.91 else '',flush=True)
   save(tmp,result)
def sheets():
 cuts=read(E/'cuts.json');time=read(E/'timing.json')
 frames=[]
 for c in cuts:
  frames.extend([c['frame'],c['frame']+max(0,c['n']//2),c['frame']+c['n']-1])
 frames+= [int((r['start']+r['end'])*30) for r in time['rows']]
 frames=sorted(set(frames))
 expr='+'.join('eq(n\\,'+str(i)+')' for i in frames)
 ff(['-threads',3,'-i',E/'captioned.mp4','-vf',f'select={expr},scale=480:270','-fps_mode','vfr','-q:v',2,E/'f%03d.jpg'])
 index={k:i+1 for i,k in enumerate(frames)}
 pairs=[(r['i'],int((r['start']+r['end'])*30)) for r in time['rows']]+[(99,cuts[-1]['frame']+300)]
 for group,items,cols,w in [('mid',pairs,3,460),('edges',[(c['line'],c['frame']+offset) for c in cuts for offset in [0,c['n']-1]],6,238)]:
  h=round(w*9/16)
  for j in range(0,len(items),cols*5):
   batch=items[j:j+cols*5];sheet=Image.new('RGB',(w*cols,(h+15)*math.ceil(len(batch)/cols)),D);d=ImageDraw.Draw(sheet)
   for z,(line,frame) in enumerate(batch):
    pic=Image.open(E/f'f{index[frame]:03}.jpg').resize((w,h));x=z%cols*w;y=z//cols*(h+15)
    sheet.paste(pic,(x,y+15));d.text((x,y),str(line)+'   '+str(frame),fill=Y)
   sheet.save(E/f'{group}{j//(cols*5)}.jpg',quality=91)
if __name__=='__main__':
 if 'asr' in sys.argv:check_words()
 if 'sheets' in sys.argv:sheets()
