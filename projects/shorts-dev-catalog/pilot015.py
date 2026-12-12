"""Capture the actual forest at the extremes and at sampled transitions. Check projected movement and the two palettes."""
from decisions import *
from PIL import Image
import csv,numpy as np
editor=R/unity/'Assets/Editor'
names=('CatalogForest015.cs',)
def inputs():
 env=inventory();plan=read(planpath(15))
 checked=check(15,plan,env)
 assert all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 return dict(files={name:sha(P/(name+'.txt')) for name in names},shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k) for x in checked for k in x['assets']},plan=sha(planpath(15)),score=hashlib.sha256(score()).hexdigest(),fps=60,resolution=[1080,1080])
cues=[*range(3,12),*range(14,19),*range(20,28)]
def score():
 return ''.join(f'{j*5+k},{i},{k},{i*3+k*.75},{k*.25}\n'for j,i in enumerate(cues)for k in range(5)).encode()
def result(d,config):
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+' 110 frames'
 with (d/'trace.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 assert len(rows)==110
 for r,t in zip(rows,score().decode().splitlines(),strict=True):assert ','.join(list(r.values())[:5])==t
 def vector(cue,k,keys):return [float(rows[cues.index(cue)*5+k][key])for key in keys.split()]
 def im(cue,k):return np.array(Image.open(d/f'{cues.index(cue)*5+k:04}.png'),dtype='int16')
 for i in [4,5]:
  for k in range(5):assert len(set(vector(i,k,'near mid far')))==1
 assert vector(6,4,'split')==[1.] and vector(6,2,'yaw')==[56.]
 assert vector(7,4,'near mid far')==[-4,-1.6,-.4]
 assert all(a<b for a,b in zip(vector(11,4,'near mid far'),vector(11,4,'mid far cloud')))
 assert vector(18,4,'ground actor')==[-1.4,2.46]
 assert vector(18,2,'ground')[0]>0
 assert vector(20,4,'ray lamp dust')==[1,0,0] and vector(21,4,'ray lamp dust')==[1,1,0]
 assert vector(22,4,'ray lamp dust')==[1,1,1]
 gray=im(24,4);warm=im(26,4);cool=im(27,4)
 assert (gray[:,:,0]==gray[:,:,1]).all() and (gray[:,:,0]==gray[:,:,2]).all()
 def delta(rgb,a,b):
  src=gray[:,:,:1]/255
  return float(abs((1-src)*np.array(a)+src*np.array(b)-rgb).max())
 errors=[delta(warm,[18,14,59],[255,195,67]),delta(cool,[0,24,56],[122,244,255])]
 assert max(errors)<1.1,errors
 hashes={}
 for j in range(110):
  name=f'{j:04}.png';f=d/name
  with Image.open(f)as img:assert img.size==(1080,1080) and max(x[1]-x[0] for x in img.getextrema())>60
  hashes[name]=sha(f)
 record=dict(inputs=config,trace=sha(d/'trace.csv'),capture=d.as_posix(),frames=hashes,measurements=dict(tiles=[10,4,1],paletteMaxError=errors))
 store(Q/'015'/('sample-'+d.name+'.json'),record);print(d,errors)
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'015').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot015-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot015-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-015'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'015'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot015.id').write_bytes(key.encode())
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogForest015.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG015_FILM="0"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
