"""First 024 camera test. D4/D5 only. A shared grid keeps the ground and the section aligned."""
from decisions import *
from PIL import Image
import numpy as np

editor=R/unity/'Assets/Editor'
name='CatalogSection024.cs'
base=Q/'024'
# elevation, relief, expose section, cavity, water, density palette, column index, camera aim
shots=[
 (28,.18,1,0,0,0,-1,4.55),(65,1,0,0,0,0,-1,5.8),
 (28,1,1,0,0,0,-1,4.55),(12,1,1,0,0,0,-1,4.5),
 (0,1,1,0,0,0,-1,4.5),(0,1,1,1,0,0,-1,4.5),
 (0,1,1,0,0,0,160,4.5),(0,1,1,1,0,0,160,4.5),
 (0,1,1,1,0,1,160,4.5),(0,1,1,1,1,0,-1,4.5),
 (0,1,1,1,1,0,268,4.5),(9,1,1,1,1,0,-1,4.5)]
def score():
 return ''.join(','.join(map(str,r))+'\n' for r in shots).encode()
def config_text(s):
 assets=s['inputs']['assets']
 paths=[(R/assets[k]['file']).relative_to(R/unity).as_posix()for k in ['D4','D5']]
 return ('\n'.join([s['folder'],*paths])+'\n').encode()
def inputs():
 env=inventory()
 framing=P/'trials/024-framing.json'
 grid=P/'trials/024-surface.json'
 draft=P/'drafts/024-framing.json'
 assert sha(framing)=='73398eb675842f15d6097292c7098840e2ce075472edc541584718a7f8a6cce6'
 assert sha(grid)=='4c02d0624313efe11c95c38b4945d3ea26f54d5ed61cdd9f0ab0d1c3fdc498f3'
 info=read(framing);s=read(grid);data=s['inputs']
 assert info['draftSha']==sha(draft) and info['sha256']==sha(base/info['receipt'])
 assert data['plan']==sha(P/'plans/024.json') and data['builder']==sha(P/'mesh024.py') and data['field']==sha(P/'island024.py')
 tasks=check(24,read(draft),env)
 assert len(tasks)==5 and all(x['inputsFound'] and x['engine']=='Unity' for x in tasks)
 for task in tasks:
  asset=data['assets'][task['shot']]
  assert [asset['file']]==task['assets'] and asset['sha256']==sha(R/asset['file'])
  assert asset['meta']==sha(R/(asset['file']+'.meta'))
 assert all(sha(W/s['folder']/p)==v for p,v in s['files'].items())
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 return dict(environment=env['Unity'],source=sha(P/(name+'.txt')),shader=shader,grid=sha(grid),draft=sha(draft),
  framing=sha(framing),score=hashlib.sha256(score()).hexdigest(),settings=hashlib.sha256(config_text(s)).hexdigest(),
  urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],size=1080)

def install(config):
 target=editor/name;src=P/(name+'.txt')
 assert sha(src)==config['source']
 if target.exists() and sha(target)!=config['source']:
  prior=sha(target)
  assert any(read(f)['source']==prior for f in base.glob('section024-*-attempt.json'))
  backup=W/(prior+'.txt')
  if not backup.exists():
   with backup.open('xb')as f:f.write(target.read_bytes())
  assert sha(backup)==prior==sha(target)
  target.write_bytes(src.read_bytes())
 if not target.exists():
  with target.open('xb') as f:f.write(src.read_bytes())
 assert sha(target)==config['source']

def inspect(d,config):
 assert read(base/(d.name+'-attempt.json'))==config
 assert sha(d.with_suffix('.csv'))==config['score'] and sha(d.with_suffix('.txt'))==config['settings']
 version,count,trees,rocks=(d/'done.txt').read_text('utf-8-sig').split()
 assert version==config['environment']['version'] and int(count)==len(shots)
 assert int(trees)>3 and int(rocks)>3
 imgs=[];hashes={};sheet=Image.new('RGB',(4*325,3*325))
 for i in range(len(shots)):
  f=d/f'{i:04}.png';hashes[f.name]=sha(f)
  with Image.open(f) as im:
   assert im.size==(1080,1080)
   arr=np.array(im.convert('RGB'));assert arr.std()>20;imgs.append(arr)
   sheet.paste(im.resize((325,325),Image.Resampling.LANCZOS),(325*(i%4),325*(i//4)))
 image=base/(d.name+'.png')
 if not image.exists():sheet.save(image)
 else:
  with Image.open(image)as im:assert im.tobytes()==sheet.tobytes()
 # Front camera shows 11.2 world units. Compare unmarked plates at fixed scale.
 assert shots[4][0]==shots[5][0]==0
 scale=1080/11.2
 def px(x,y):return (round(540+x*scale),round(540-(y-4.5)*scale))
 def sample(n,x,y):
  u,v=px(x,y)
  return tuple(map(int,imgs[n][v,u]))
 def delta(n,m):return np.any(imgs[n]!=imgs[m],axis=2)
 def close(n,x,y,c):return max(abs(a-b)for a,b in zip(sample(n,x,y),c))<=2
 changed=delta(4,5);water=delta(5,9)
 assert changed.sum()>60000 and not changed[:px(0,4.7)[1]].any()
 assert water.sum()>13000 and not water[:,px(1.4,0)[0]:].any()
 assert close(4,0,3,(161,114,87)) and close(5,0,3,(19,40,70))
 assert close(9,0,2.5,(21,155,197)) and close(9,3.24,2.2,(19,40,70))
 rows=np.loadtxt(W/read(P/'trials/024-surface.json')['folder']/'section.csv',delimiter=',')
 markers=[]
 for n,index,points in [(6,160,1),(7,160,3),(10,268,3)]:
  x=rows[index,0]
  for y in rows[index,1:points+1]:
   assert close(n,x,y,(255,219,72))
   markers.append([n,*px(x,y)])
 note=dict(config=config,folder=d.name,frames=hashes,meshTriangles=[int(trees),int(rocks)],sheet=sha(image),
  marks=markers,cavityPixels=int(changed.sum()),waterPixels=int(water.sum()),humanApproved=False,fullCapture=False)
 path=base/(d.name+'.json')
 if not path.exists():store(path,note)
 assert read(path)==note
 print(d.name,sha(path),markers,flush=True)

def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot024-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('section024-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return inspect(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-024'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(base/(d.name+'-attempt.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   with d.with_suffix('.txt').open('xb')as f:f.write(config_text(read(P/'trials/024-surface.json')))
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogSection024.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG024_JOB=key),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and sha(editor/name)==config['source']
  inspect(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
