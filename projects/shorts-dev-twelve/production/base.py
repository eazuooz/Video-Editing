import os,sys,subprocess,hashlib,json,time,contextlib,uuid,tempfile,math
from pathlib import Path
H=Path(__file__).resolve().parent;P=H.parent;R=P.parents[1]
B=Path('D:/YamyamProduction')/P.name/'v1'
A,W,O,Q=[B/x for x in ['audio','work','output','review']]
for x in A,W,O,Q:x.mkdir(exist_ok=True,parents=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode())
episodes={}
for line in (H/'lines.txt').read_text('utf8').splitlines():
 if line.startswith('#'):
  id_,top,bot,game=line[1:].split('|');ep=episodes[id_]=dict(top=top,bot=bot,game=game,cues=[])
 elif line:
  ko,en,tag=line.split('|');ep['cues'].append(dict(ko=ko,en=en,tag=tag,key=f"{id_}-{len(ep['cues']):02}"))
sys.path.insert(0,str(R/'production/batches/elden-ring-development-36-20261121'))
import make_approved_voice_v2 as approved
@contextlib.contextmanager
def reserve(phase):
 assert Path(tempfile.gettempdir()).resolve()==(B/'temp').resolve()
 ctl=read(R/'shared/publishing/video-production-control.json');assert ctl['shortsReferenceGameSwapPolicy']['id']=='shorts-reference-game-swap-v1'
 assert read(P/'project.json')['slug']==P.name and len(episodes)==12
 g=approved.resource_guard();g.OWNER=P.name;g.PROTOCOL='dev-twelve-v1'
 worker=g.SingleWorker(path=W/'worker.json');worker.acquire()
 token=uuid.uuid4().hex;owned=False
 try:
  for i in range(1800):
   reason=g.busy_reason()
   if not reason and any((p.info['name'] or '').lower().startswith('unrealeditor') for p in g.psutil.process_iter(['name'])):reason='External Unreal capture'
   if not reason and (phase!='asr' or approved.headroom()[0]>=9216):
    try:
     with g.LEASE.open('x',encoding='utf8') as f:
      json.dump(dict(owner=g.OWNER,protocol=g.PROTOCOL,token=token,**g.identity(),phase=phase,output=str(B)),f)
     owned=True
     break
    except FileExistsError:reason='Shared resource acquired by another worker'
   if i%8==0:print('Waiting',reason,approved.headroom(),flush=True)
   time.sleep(7)
  else:raise RuntimeError('No resource window')
  if why:=g.busy_reason(own_token=token):raise RuntimeError(why)
  print('Guard passed',phase,approved.headroom(),flush=True)
  yield
 finally:
  if owned and g.LEASE.exists():
   rec=read(g.LEASE)
   if g.ours(rec) and rec['token']==token:g.LEASE.unlink()
  worker.close()
def voice():
 sys.path.insert(0,str(R/'qwen3-tts'))
 import render_narration as e
 pins=read(approved.APPROVED)['inputs']
 assert sha(e.REFERENCE)==pins['reference'] and sha(e.REFERENCE_TEXT_PATH)==pins['referenceText']
 e.CHUNK_DIR=A;e.OUTPUT_DIR=A;e.MAX_RENDER_ATTEMPTS=1;e.MAX_NEW_TOKENS=4096
 cues=[c for ep in episodes.values() for c in ep['cues']]
 items=[e.RenderItem(c['key'],c['ko'],A/(c['key']+'.wav')) for c in cues]
 cfg=dict(lines=sha(H/'lines.txt'),engine=sha(Path(e.__file__)),model=e.MODEL_DIR.name,reference=pins['reference'],referenceText=pins['referenceText'])
 assert not (A/'id.json').exists() or read(A/'id.json')==cfg
 save(A/'id.json',cfg)
 missing=[v for v in items if not v.path.exists()]
 if missing:
  with reserve('narration'):
   e.load_tts_dependencies()
   total=e.torch.cuda.get_device_properties(0).total_memory
   e.torch.cuda.set_per_process_memory_fraction(min(1.0,7168*1024*1024/total),0)
   e.render_chunks(missing,batch_size=1)
 save(H/'voice-proof.json',dict(config=cfg,items=[approved.pcm(it.path) for it in items]))
if __name__=='__main__':
 save(P/'project.json',dict(slug=P.name,title='게임 개발 실험실 12편',format='shorts',status='production',paths=dict(script=(H/'script.json').relative_to(R).as_posix()),output=str(O)))
 save(H/'script.json',dict(scenes=[dict(id=k,title=v['top']+' '+v['bot'],lines=[c['ko'] for c in v['cues']]) for k,v in episodes.items()]))
 save(H/'review-ledger.json',dict(temp=str(B/'temp'),cache=str(B/'cache'),humanReview=False,uploaded=False,scope=list(episodes)))
 save(H/'checkpoint.json',dict(status='preparing-local-only',scope=list(episodes),choice='추천 12편 • 자체 게임 예시와 한영 자막 • 승인 화자 • 분석 원본 재사용 금지'))
 voice()
