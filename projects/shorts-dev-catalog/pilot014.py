"""Render a native Unity room, compare pixel-program samples to the independent test vectors."""
from decisions import *
from PIL import Image
import csv,pixel014,numpy as np
editor=R/unity/'Assets/Editor'
names=('CatalogPixel014.cs','CatalogPixel014.shader')
def inputs():
 env=inventory();plan=read(planpath(14))
 checked=check(14,plan,env)
 assert all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 assert pixel014.test()==read(P/'fixtures/014-sampling.json')
 return dict(files={name:sha(P/(name+'.txt')) for name in names},shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k) for x in checked for k in x['assets']},plan=sha(planpath(14)),fps=60,resolution=[1080,1080])
def verify(d):
 with (d/'grid.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 seen=set();worst=0
 for row in rows:
  k,s,x,y,r,g,b=map(int,row.values());a,b0=pixel014.src(x,y,k*1.5,s)
  rgb=pixel014.light(x,y,k*1.5,s,(a*9/255,b0*12/255,63/255))
  dif=max(abs(q-round(v*255)) for q,v in zip((r,g,b),rgb))
  assert dif<=1,(row,rgb)
  worst=max(worst,dif);seen.add((k,s,x,y))
 assert seen=={(k,s,x,y) for k in range(3) for s in range(6) for x in range(16) for y in range(12)}
 return dict(samples=len(seen),maxQuantizationDifference=worst,sha256=sha(d/'grid.csv'))
def result(d,config):
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+' 36 frames'
 checks=verify(d);hashes={};metrics=[]
 for i in range(6):
  frames=[]
  for j in range(6):
   name=f'{j}-{i:04}.png';f=d/name
   with Image.open(f) as im:
    assert im.size==(1080,1080)
    frames.append(np.asarray(im,dtype='int16'))
   hashes[name]=sha(f)
  a,b,c,e,f,g=frames
  assert np.array_equal(a[:630],c[:630]) and np.array_equal(a[:630],e[:630])
  assert np.max(abs(a[:,:,:2]-b[:,:,:2]))==0
  assert np.mean(b[:,:,2]-a[:,:,2])>24
  assert np.mean(abs(a[630:]-e[630:]))>2 and np.mean(abs(a[630:]-c[630:]))>5
  assert np.max(abs(c[630:,:940]-a[630:,135:1075]))<=1
  assert np.mean(f-e)>4 and np.mean((g-f)[270:365,650:760,0])>20
  assert np.max(abs((g-f)[:,:175]))<=1
  metrics.append(dict(stillTop=630,shiftPx=135,rippleMAD=round(float(np.mean(abs(a[630:]-e[630:]))),3),nearGain=round(float(np.mean((g-f)[270:365,650:760,0])),3)))
 record=dict(inputs=config,trace=sha(d/'trace.csv'),capture=d.as_posix(),frames=hashes,grid=checks,measurements=metrics)
 store(Q/'014'/('sample-'+d.name+'.json'),record)
 print(d,checks,metrics[0])
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'014').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot014-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot014-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-014'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'014'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot014.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogPixel014.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
