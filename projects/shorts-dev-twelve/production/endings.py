from take import *
clear={'11-04':('한 칸 앞에서는 높이를 하나만큼 내려요.','One step ahead, lower the point by one unit.'),'11-05':('두 칸 앞에선 두 배가 아니라 네 배 내려요.','Two steps out, the drop is four times as large.'),'11-06':('세 칸 앞에선 아홉 배를 내립니다.','Three steps out, the drop is nine times as large.'),'09-06':('한 구절의 길이는 두 박으로 맞췄어요.','Each phrase lasts two beats.'),'06-08':('다른 칸에 기록을 마치고 검사해야,','Only once we finish and check the other slot')}
def metric(path):
 x,sr=sf.read(path)
 assert sr==24000
 return dict(sha256=sha(path),seconds=round(len(x)/sr,3),last50=round(float(np.sqrt(np.mean(x[-1200:]**2)/np.mean(x*x))),4),last12=round(float(np.sqrt(np.mean(x[-300:]**2)/np.mean(x*x))),4))
def collect():
 assert (H/'voice-proof.json').exists()
 data={c['key']:metric(A/(c['key']+'.wav')) for ep in episodes.values() for c in ep['cues']}
 candidates=[k for k,v in data.items() if v['last12']>.5 or v['last50']>.75]
 print('candidates',candidates)
 save(H/'endings.json',dict(metrics=data,recheck=candidates))
def record(keys):
 sys.path.insert(0,str(R/'qwen3-tts'))
 import render_narration as e
 cfg=read(A/'id.json');assert sha(e.REFERENCE)==cfg['reference'] and sha(e.REFERENCE_TEXT_PATH)==cfg['referenceText'] and cfg['lines']==sha(H/'lines.txt') and cfg['engine']==sha(Path(e.__file__))
 folder=A/'second';folder.mkdir(exist_ok=True)
 cues={c['key']:c['ko'] for ep in episodes.values() for c in ep['cues']}
 items=[e.RenderItem(key,clear[key][0] if key in clear else cues[key],folder/(key+'.wav')) for key in keys if not (folder/(key+'.wav')).exists()]
 if items:
  e.CHUNK_DIR=folder;e.OUTPUT_DIR=folder;e.MAX_RENDER_ATTEMPTS=2;e.MAX_NEW_TOKENS=4096
  with reserve('ending-clarity'):
   e.load_tts_dependencies()
   total=e.torch.cuda.get_device_properties(0).total_memory
   e.torch.cuda.set_per_process_memory_fraction(min(1.0,7168*1024*1024/total),0)
   e.render_chunks(items,batch_size=1)
 a={k:metric(folder/(k+'.wav')) for k in keys};print(a)
 save(H/'alternates.json',a)
def apply_replacements():
 if not (H/'selection.json').exists():return
 a=read(H/'alternates.json')
 for k in read(H/'selection.json')['keys']:
  assert a[k]==metric(A/'second'/(k+'.wav'))
  ep,j=k.split('-')
  c=episodes[ep]['cues'][int(j)];c['subdir']='second'
  if k in clear:
   c['ko'],c['en']=clear[k]
   sc=read(H/'script.json');sc['scenes'][int(ep)-1]['lines'][int(j)]=c['ko'];save(H/'script.json',sc)
if __name__=='__main__':
 if sys.argv[1]=='scan':collect()
 if sys.argv[1]=='record':record(sys.argv[2:])
