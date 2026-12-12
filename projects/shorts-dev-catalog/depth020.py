"""Unity D1 measurement. Calibrate the light map on a known volume, then find actual mesh occlusion."""
from decisions import *
import numpy as np
from PIL import Image
from math import tan,radians
editor=R/unity/'Assets/Editor'
names=('HarborProbe020.cs','HarborDepth020.shader')
def inputs():
 env=inventory();draft=P/'drafts/020-bounded.json'
 checked=check(20,read(draft),env)
 assert all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 evidence=read(P/'trials/020-harbor.json')
 ref=read(P/'trials/020-depth.json')
 assert ref['framing']==sha(P/'trials/020-framing.json') and sha(draft)==read(P/'trials/020-framing.json')['draftSha']
 assert ref['shader']==sha(P/(names[1]+'.txt')) and ref['source']==sha(P/'projection020.py')
 assert all(sha(R/f)==v for f,v in evidence['assets'].items())
 fence,=[k for k in evidence['assets'] if k.endswith('EA_Enviro_Fence_01a.fbx')]
 assert sha(Path(evidence['path']))==ref['reference']
 return dict(files={name:sha(P/(name+'.txt')) for name in names},environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets=evidence['assets'],plan=sha(draft),cpu=sha(P/'trials/020-depth.json'),fence=Path(fence).relative_to(unity).as_posix(),importSettings=sha(R/(fence+'.meta')))
def result(d,config):
 info=(d/'done.txt').read_text('utf-8-sig').splitlines()
 assert info[0]==config['environment']['version'] and int(info[2])>0 and int(info[3])>12
 ref=read(P/'trials/020-depth.json')
 assert sha(P/'trials/020-depth.json')==config['cpu']
 report=[];panels=Image.new('RGB',(1152,1152),'#101d32');maps={};hashes={}
 for j,checkrow in enumerate(ref['checks']):
  n=checkrow['resolution'];data={}
  for tag in ['floor','box','fence']:
   f=d/f'{tag}{n}.bin';a=np.fromfile(f,dtype='<f4').reshape(n,n)
   hashes[f.name]=sha(f)
   assert np.isfinite(a).all() and .1<float(a.min())<38
   data[tag]=a
  def score(flip):
   return max(abs(data[tag][row['flippedRow'] if flip else row['sample'][1],row['sample'][0]]-row[goal]) for tag,goal in [('floor','floorLinearZ'),('box','firstLinearZ')]for row in checkrow['samples'])
  errs=[float(score(f))for f in [False,True]]
  flip=errs[1]<errs[0]
  assert min(errs)<.002 and max(errs)>1,(n,errs)
  if flip:data={k:v[::-1]for k,v in data.items()}
  covered=data['fence']+.002<data['floor']
  assert covered.any()
  maps[n]=data
  for k,tag in enumerate(data):
   a=data[tag];depth=np.clip((a-3.5)/16,0,1)
   rgb=np.stack([58+110*depth,87+120*depth,102+134*depth],2).astype('uint8')
   rgb[a+.002<data['floor']]=(255,187,61)
   panels.paste(Image.fromarray(rgb[::-1]).resize((384,384),Image.Resampling.NEAREST),(k*384,j*384))
  report.append(dict(size=n,flipped=bool(flip),errors=errs,meshCells=int(covered.sum())))
 assert len(set(r['flipped']for r in report))==1
 def probe(x,y):
  # A common normalized (u,v) for all grids. Compare receiver and fence at the nearest pixel.
  points=[]
  for n,m in maps.items():
   i=int((x+.5)*n/128);j=int((y+.5)*n/128)
   first=float(m['fence'][j,i]);floor=float(m['floor'][j,i])
   points.append(dict(n=n,sample=[i,j],first=first,floor=floor,behind=first+.002<floor))
  p=points[-1];z=p['floor']
  return dict(target=[((x+.5)/64-1)*tan(radians(36))*z,0,z],readings=points)
 def pick(shadow):
  valid=[]
  for x in range(35,99):
   for y in range(1,23):
    p=probe(x,y);px,_,pz=p['target']
    if all(r['behind']==shadow for r in p['readings']) and all(4.295<=r['first']<=4.555 for r in p['readings'] if shadow) and 6.4<pz<9.1:
     idx=maps[128]['fence'][y-1:y+2,x-1:x+2]+.002<maps[128]['floor'][y-1:y+2,x-1:x+2]
     cost=(px-(0 if shadow else 2.5))**2+(pz-8)**2+np.count_nonzero(idx!=shadow)
     valid.append((cost,p))
  return min(valid,key=lambda t:t[0])[1] if valid else None
 samples=[pick(True),pick(False)]
 page=Q/'020'/('depth-'+d.name+'.png');panels.save(page)
 packet=dict(config=config,driver=sha(Path(__file__)),folder=d.as_posix(),files=hashes,hash=sha(d/'done.txt'),inventory=info,calibration=report,samples=samples,sheet=sha(page),available=all(samples),fullCapture=False)
 store(page.with_suffix('.json'),packet)
 print(info,report,[p and p['target']for p in samples],page)
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'020').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'depth020-worker.json');ticket.acquire()
 try:
  assert Path(os.environ['TEMP']).resolve().is_relative_to(D.resolve())
  (Q/'020').mkdir(exist_ok=True)
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('depth020-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-020'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'020'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'depth020.id').write_bytes(key.encode())
   with d.with_suffix('.assetpath').open('xb')as f:f.write(config['fence'].encode())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','HarborProbe020.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG020_PROBE="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
