"""Targeted proof sheets and CPU transcription of both soundtracks. Preserve take time stamps."""
from edit import *
import difflib,re
def check_words(spoken_path=None):
 os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',CUDA_VISIBLE_DEVICES='-1',OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',KMP_BLOCKTIME='0')
 import torch
 from transformers import pipeline
 torch.set_num_threads(3)
 f=next(s.parent for s in (Path.home()/'.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots').glob('*/model.safetensors'))
 asr=pipeline('automatic-speech-recognition',model=str(f),device=-1,dtype=torch.float32)
 if 'afterpickup' in sys.argv:
  import time
  for _ in range(300):
   if (E/'pickup.json').exists():break
   time.sleep(2)
  assert (E/'pickup.json').exists()
 rows=read(E/'timing.json')['rows']
 spoken=read(spoken_path or (V/'lines.json'))
 def key(s):return re.sub('[^가-힣0-9a-z]','',s.lower())
 for tag,path in [('voice',E/'narration.wav'),('mix',E/'captioned.mp4')]:
  if tag=='mix':
   import time
   for _ in range(600):
    if (E/'checks.json').is_file() and (E/'checks.json').stat().st_mtime>(E/'timing.json').stat().st_mtime:break
    time.sleep(3)
   else:raise TimeoutError('Final video verification is not ready')
   assert sha(path)==read(E/'checks.json')['captioned']['sha256']
  pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','16000','-ac','1','-f','f32le','pipe:1']),np.float32)
  tmp=E/f'words-{tag}.json'
  result=read(tmp) if tmp.is_file() else {}
  # Pack whole sentences into the recognizer window, even in slower lessons.
  starts=[0]
  for i,r in enumerate(rows):
   if i>starts[-1] and (i-starts[-1]>=4 or (r['first']+r['count']-rows[starts[-1]]['first'])>28*60):
    starts.append(i)
  for j,stop in zip(starts,starts[1:]+[len(rows)]):
   group=rows[j:stop]
   start=int(group[0]['first']*16000/60)
   end=int((group[-1]['first']+group[-1]['count'])*16000/60)
   assert end-start<30*16000
   chunk=pcm[start:end];digest=hashlib.sha256(chunk.tobytes()).hexdigest()
   if result.get(str(j),{}).get('sha256')==digest:continue
   expected=' '.join(s['text'] for s in spoken[j:stop])
   heard=asr(dict(raw=chunk.copy(),sampling_rate=16000),generate_kwargs=dict(language='ko',task='transcribe',num_beams=1),return_timestamps=False)['text'].strip()
   ratio=difflib.SequenceMatcher(None,key(expected),key(heard)).ratio()
   result[str(j)]=dict(sha256=digest,ref=expected,heard=heard,ratio=ratio)
   print(tag,j+1,round(ratio,3),heard if ratio<.91 else '',flush=True)
   save(tmp,result)
def levels(voice_path=None):
 data=read(E/'timing.json'); report=read(E/'checks.json')
 raw=sf.read(E/'narration.wav',dtype='float32')[0]
 master=sf.read(E/'final-mix.wav',dtype='float32')[0].mean(axis=1)
 encoded=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(E/'captioned.mp4'),'-vn','-ar','48000','-ac','1','-f','f32le','pipe:1']),np.float32)
 music=sf.read(E/'music.wav',dtype='float32')[0].mean(axis=1)
 def rms(a):
  return 10*np.log10(1e-10+np.mean(a.astype(np.float64)**2,axis=-1))
 def blocks(a):return rms(a[:len(a)//2400*2400].reshape(-1,2400))
 out=[];flags=[]
 for row in data['rows']:
  i=row['i']
  take=sf.read(voice_path(row['key']) if voice_path else V/f'voice/{i:02}.wav',dtype='float32')[0]
  k=round(row['start']*48000)
  assert np.max(np.abs(raw[k:k+len(take)]-take))<1e-6
  u=blocks(take);active=u>max(-44,np.percentile(u,85)-21)
  stats={}
  for name,arr in [('source',raw),('mix',master),('aac',encoded),('music',music)]:
   x=blocks(arr[k:k+len(take)])
   stats[name]=round(float(np.median(x[active])),2)
   if name=='aac':
    # Slide a half-second window every 50 ms. Ignore pauses and unvoiced gaps.
    for t in range(len(x)-9):
     a=active[t:t+10]
     if a.sum()<6: continue
     if np.median(x[t:t+10][a])<=stats[name]-6:
      flags.append([i,'quiet',round(k/48000+t*.05,3)])
  if out and abs(stats['aac']-out[-1]['aac'])>=3:flags.append([i,'join',row['start']])
  out.append(dict(line=i,**stats))
 save(E/'levels.json',dict(rows=out,flags=flags,master=report['captioned']['sha256']))
 print(len(out),'sources aligned. Per-line active median range, dBFS',min(x['aac'] for x in out),max(x['aac'] for x in out))
 print('Largest adjacent change',round(max(abs(x['aac']-y['aac']) for x,y in zip(out,out[1:])),2),'minimum voice-over-bed margin',round(min(x['aac']-x['music'] for x in out),2),'flags',flags)
def sheets():
 cuts=read(E/'cuts.json');time=read(E/'timing.json')
 frames=[]
 for c in cuts:
  frames.extend([c['frame'],c['frame']+max(0,c['n']//2),c['frame']+c['n']-1])
 frames+= [int((r['start']+r['end'])*30) for r in time['rows']]
 frames=sorted(set(frames))
 def select(items):
  if len(items)<12:return '('+'+'.join('eq(n\\,'+str(i)+')' for i in items)+')'
  half=len(items)//2
  return '('+select(items[:half])+'+'+select(items[half:])+')'
 expr=select(frames)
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
 if 'levels' in sys.argv:levels()
