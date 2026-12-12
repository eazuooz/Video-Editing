"""Finite local production run. Frozen catalog and previous outputs are read-only inputs."""
import os,sys,json,hashlib,uuid,subprocess,tempfile,contextlib,time,shutil
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
D=Path('D:/YamyamProduction')/P.name/'v1'
W,Q,A,O=[D/k for k in ('work','review','audio','output')]
prev=R/'projects/shorts-dev-twelve/production/spatial'
v3=D.parents[1]/'shorts-dev-twelve/v3'
refs=D.parents[1]/'shorts-game-dev-catalog/v1/work'
cat=R/'production/batches/shorts-game-dev-catalog-20261212/catalog.json'
sys.path.insert(0,str(R/'production/batches/elden-ring-development-36-20261121'))
import make_approved_voice_v2 as approved
def read(p):return json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def store(p,v):
 b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
 if p.exists() and p.read_bytes()==b:return
 p.parent.mkdir(exist_ok=True,parents=True)
 tmp=p.with_suffix('.'+uuid.uuid4().hex+'.tmp');tmp.write_bytes(b);os.replace(tmp,p)
assert sha(cat)=='9f95707d644cade2e86bb47bc1e3f3dd3106788d3bd4a9745ba9c29042350612'
catalog=read(cat)
rows={r['n']:r for r in catalog['rows'] if r['status']!='제외'}
assert list(rows)==list(range(1,209))
scope={n:r for n,r in rows.items() if r['status'] in ('제작 후보','기존작 대조')}
assert list(scope)==list(range(13,205))
codes=[k for r in scope.values() for k in r['refs']]
assert len(set(codes))==len(codes)==207
def source(code):return catalog['sources'][code]
def disk():
 assert Path(tempfile.gettempdir()).resolve()==(D/'temp').resolve()
 assert shutil.disk_usage(D).free>24*1024**3,'Keep 24 GiB free on the production drive'
def guard():
 g=approved.resource_guard();g.OWNER=P.name;g.PROTOCOL='shorts-dev-catalog-v1';return g
@contextlib.contextmanager
def reserve(phase):
 disk();ctl=read(R/'shared/publishing/video-production-control.json')
 assert ctl['shortsReferenceGameSwapPolicy']['upgrade']['id']=='shorts-reference-upgrade-v1'
 assert read(P/'project.json')['slug']==P.name and read(P/'queue.json')['catalogSha']==sha(cat)
 g=guard();worker=g.SingleWorker(path=W/'worker.json');worker.acquire()
 token=uuid.uuid4().hex;owned=False
 def busy():
  if any((p.info['name'] or '').lower().startswith('unrealeditor') for p in g.psutil.process_iter(['name'])):return 'Another editor is active'
  if phase=='asr' and approved.headroom()[0]<9216:return 'ASR needs 9 GiB'
  return g.busy_reason(own_token=token) if owned else g.busy_reason()
 try:
  for i in range(1800):
   why=busy()
   if not why:
    try:
     with g.LEASE.open('x',encoding='utf8') as f:
      json.dump(dict(owner=g.OWNER,protocol=g.PROTOCOL,token=token,**g.identity(),phase=phase,output=str(D)),f)
     owned=True;break
    except FileExistsError:why='Another worker claimed the lease'
   if i%16==0:print('Resource check pending',approved.headroom(),flush=True)
   time.sleep(7)
  else:raise TimeoutError('No free resource window')
  if busy():raise RuntimeError('Resource status changed before launch')
  print('Guard passed',phase,approved.headroom(),flush=True)
  yield
 finally:
  if owned and g.LEASE.exists():
   rec=read(g.LEASE)
   if g.ours(rec) and rec['token']==token:g.LEASE.unlink()
  worker.close()
def init():
 disk()
 assert read(prev/'checkpoint.json')['ready']==12
 assert all(sha(v3/'output'/k/name)==s for k,v in read(prev/'delivery.json').items() for name,s in v['files'].items())
 baseline={}
 for k in codes:
  info=source(k);vf=refs/info['media'];af=refs/info['audio'];mf=refs/info['local']
  assert sha(vf)==info['sha256']
  baseline[k]=dict(videoSha=info['sha256'],audioSha=sha(af),combinedSha=sha(mf),seconds=info['duration'],url=info['url'])
 obj=dict(slug=P.name,title='게임 개발 실험실 013–204',format='shorts',version='v1',status='production',paths=dict(queue=(P/'queue.json').relative_to(R).as_posix(),review=(O/'review.html').as_uri(),work=(O/'work.html').as_uri()),output=str(O),uploaded=False,userApproved=False)
 assert not (P/'project.json').exists()
 store(P/'queue.json',dict(catalogSha=sha(cat),previousDelivery=sha(prev/'delivery.json'),sourceRows=225,topics=208,new=list(scope),previousLocal=list(range(1,13)),reserved=list(range(205,209)),revisit=list(range(186,205)),authority='2026-12-13 전체 목록 제작 및 3차 대조 검수 반복 요청. PC 로컬 검수만. 기존 12편과 예약 4편은 보존. 자동 게시 없음.',entries=[dict(n=n,code=r['code'],refs=r['refs'],title=r['title'],previous=r['previous'],link=r['link']) for n,r in scope.items()],sources=baseline))
 store(P/'project.json',obj)
 print('Verified old delivery, catalog and reference files',len(baseline))
if __name__=='__main__' and sys.argv[1:] == ['init']:init()
