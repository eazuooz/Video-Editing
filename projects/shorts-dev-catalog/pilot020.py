"""Test the real fence, moving boat and packed shadow masks before locking the harbor edit."""
from decisions import *
import depth020, numpy as np
from PIL import Image,ImageDraw
editor=depth020.editor
def inputs():
 plan=P/'drafts/020-bounded.json';info=read(P/'trials/020-mesh-depth.json')
 ref=Q/'020'/info['measurement']
 assert info['sha256']==sha(ref) and info['config']==depth020.inputs()
 assert all(sha(editor/n)==v for n,v in info['config']['files'].items())
 assert sha(P/'depth020.py')==info['driver']
 assert all(sha(Path(read(ref)['folder'])/k)==h for k,h in info['raw'].items())
 allassets=info['config']['assets']
 names=[next(Path(f).relative_to(unity).as_posix() for f in allassets if name in f)for name in ('LightHouse','Fence','Tower_02a')]
 return dict(depth=sha(P/'trials/020-mesh-depth.json'),files={n:sha(P/(n+'.txt')) for n in ['CatalogHarbor020.cs','HarborStudy020.shader']},
  environment=info['config']['environment'],assets=allassets,names=names,imports={n:sha(R/unity/(n+'.meta'))for n in names},
  fps=60,resolution=[1080,1080],score=hashlib.sha256(score()).hexdigest(),plan=sha(plan))
def keys():
 return [(c,k)for c in [3,4,5,6,8,9,10,11,12,13,14,15,16,17,18,19,20,23,24,25,26,27,28,29,30,32,33,34,35,36] for k in (0,22,53,84,100)]
def row(j,c,t,sec):
 return json.dumps(dict(frame=j,cue=c,t=t,sec=sec),separators=(',',':'))+'\n'
def score():
 return ''.join(row(j,c,k/100,3*c+k*.03) for j,(c,k) in enumerate(keys())).encode()
def measure(d):
 raw={f.name:sha(f)for f in d.glob('*.bin')}
 def a(tag,n):
  data=np.fromfile(d/(tag+'.bin'),dtype='<f4').reshape(n,n)
  assert np.isfinite(data).all()
  return data
 rail=a('rail',128);closed=float(rail[12,63]);op=float(rail[14,91])
 blob=np.fromfile(d/'rgba.bin',np.uint8).reshape(256,256,4)
 masks=[]
 for k in range(4):
  y,x=np.nonzero(blob[:,:,k]>127)
  masks.append(dict(pixels=int(x.size),x=float(x.mean()) if x.size else None,y=float(y.mean()) if y.size else None))
 p=a('step32',32);q=a('step64',64)
 counts={k:int((a(k,n)<35).sum())for k,n in [('step32',32),('step64',64),('close',64),('far',64),('left',256),('right',256)]}
 return dict(maps=raw,occluded=closed,clear=op,layers=masks,values=np.unique(blob).tolist(),shadowCounts=counts)
def result(d,config):
 assert (d/'done.txt').read_text('utf-8-sig').strip()==config['environment']['version']+f' {len(keys())} frames'
 mesh=(d/'mesh.txt').read_text('utf-8-sig').splitlines();assert len(mesh)==3
 rows=[json.loads(s)for s in (d/'trace.txt').read_text('utf-8-sig').splitlines()]
 assert len(rows)==len(keys())==len(list(d.glob('*.png')))
 checks=measure(d);base=Q/'020';hashes={}
 sheets={}
 for group in range(3):
  image=Image.new('RGB',(5*226,10*248),'#132238');pen=ImageDraw.Draw(image)
  for k in range(50):
   j=group*50+k
   cue,pct=keys()[j];t=rows[j]
   assert t['frame']==j and t['cue']==cue and abs(t['phase']-pct/100)<.0001
   f=d/f'{j:04}.png';hashes[f.name]=sha(f)
   with Image.open(f)as pic:
    assert pic.size==(1080,1080)
    x=k%5*226;y=k//5*248
    image.paste(pic.resize((225,225),Image.Resampling.LANCZOS),(x,y))
    pen.text((x+6,y+226),f'{cue:02}  {pct}%  /  {j}')
  photo=base/f'light-{d.name}-{group}.jpg';image.save(photo,quality=95)
  sheets[photo.name]=sha(photo)
 report=base/('sample-'+d.name+'.json')
 store(report,dict(inputs=config,trace=sha(d/'trace.txt'),mesh=mesh,capture=d.as_posix(),frames=hashes,sheets=sheets,checks=checks,approved=False))
 print(d.name,sha(report),{k:v for k,v in checks.items()if k!='maps'})
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'].get(name) for f in (Q/'020').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot020-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot020-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-020'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'020'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot020.id').write_bytes(key.encode())
   with d.with_suffix('.paths').open('xb')as f:f.write(('\n'.join(config['names'])+'\n').encode())
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogHarbor020.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG020_FILM="0"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
