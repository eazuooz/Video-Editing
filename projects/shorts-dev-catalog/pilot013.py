"""Finite Unity 013 cockpit pilot. Serialize behind the reference batch and existing ownership guard."""
from decisions import *
import csv
from PIL import Image
editor=R/unity/'Assets/Editor'
src=P/'CatalogDive013.cs.txt'
target=editor/'CatalogDive013.cs'
def inputs():
 env=inventory();plan=read(planpath(13))
 checked=check(13,plan,env)
 assert all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 return dict(source=sha(src),shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k) for x in checked for k in x['assets']},plan=sha(planpath(13)),fps=60,resolution=[1080,1080])
def result(d,config):
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+' 250 frames'
 with (d/'trace.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 assert len(rows)==250 and len(list(d.glob('*.jpg')))==250
 by={(r['shot'],int(r['variant']),int(r['frame'])):r for r in rows}
 assert len(by)==len(rows)
 for t in range(120):
  a,b=[by['D4',j,t] for j in range(2)]
  assert all(a[k]==b[k] for k in ['air','worldX','worldY','yawDegrees'])
  assert a['screenAlarm']=='False' and b['screenAlarm']=='True'
 assert float(by['D4',1,0]['worldX'])==540 and float(by['D4',1,119]['worldX'])<0
 checks={}
 for f in sorted(d.glob('*.jpg')):
  with Image.open(f) as im:
   im.load();assert im.size==(1080,1080)
  checks[f.name]=sha(f)
 for t in range(120):assert checks[f'D4-0-{t:03}.jpg']!=checks[f'D4-1-{t:03}.jpg']
 record=dict(inputs=config,trace=sha(d/'trace.csv'),capture=d.as_posix(),frames=checks,turnSamplesPerVariant=120,otherKeyframes=10,claim='Projected anchor and matching yaw traces. Images require separate visual review.',accepted=False)
 store(Q/'013'/('sample-'+d.name+'.json'),record)
 print(d,'250 images decoded, same camera, alarm toggled',flush=True)
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot013-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot013-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve previous attempt and inspect first'
  print('Pilot identity',key,'waiting for batch to release',flush=True)
  while (W/'batch.json').exists():
   old=read(W/'batch.json')
   if not g.ours(old) or not g.alive(old):raise RuntimeError('Check prior batch identity')
   time.sleep(12)
  assert inputs()==config
  with reserve('unity-pilot-013'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   if target.exists() and sha(target)!=config['source']:
    old=sha(target)
    assert any(old==read(proof)['inputs']['source'] for proof in (Q/'013').glob('sample-pilot013-*.json'))
    archive=W/(old+'.cs.txt')
    if not archive.exists():archive.write_bytes(target.read_bytes())
    assert sha(archive)==old==sha(target)
    target.write_bytes(src.read_bytes())
   if not target.exists():
    with target.open('xb') as f:f.write(src.read_bytes())
   assert sha(target)==config['source']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot013.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogDive013.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and sha(target)==config['source']
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
