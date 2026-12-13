"""Guarded quarry test. Inspect grips, machine alignment, river contact and six-stone pause."""
from decisions import *
from PIL import Image
import csv,numpy as np
editor=R/unity/'Assets/Editor'
names=('CatalogQuarry022.cs',)
from score022 import row,check_clips
def inputs():
 env=inventory();draft=P/'drafts/022-framing.json';p=read(draft)
 framing=P/'trials/022-framing.json';proof=read(framing)
 assert sha(framing)=='b0f2917cf80f5267c8cb88cc523a6768e4a23f4c4ba168f10732bedb1c7cc0af'
 assert sha(draft)==proof['draftSha'] and sha(Q/'022'/proof['receipt'])==proof['sha256']
 assert sha(P/'CatalogCourier021.cs.txt')=='eea241860ddb0bf3a422a2c7c58ff29459d5938a2883750f6a30aacadd18bcba'
 block=P/'trials/022-blocking.json'
 assert sha(block)=='095df6f236a865da076b056ffe530c134a2c287c216c98831aa03bad2317b7d3'
 assert sha(P/'pose022.py')==read(block)['source']
 assert check_clips()==read(block)['samples']
 checked=check(22,p,env)
 assert all(x['inputsFound'] and x['engine']=='Unity'for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 return dict(framing=sha(framing),motionModel=sha(block),actorLibrary=sha(P/'CatalogCourier021.cs.txt'),poses=sha(P/'pose022.py'),fixture=sha(P/'score022.py'),materials=extra(),files={name:sha(P/(name+'.txt'))for name in names},shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k)for x in checked for k in x['assets']},plan=sha(draft),score=hashlib.sha256(score()).hexdigest(),fps=60,resolution=[1080,1080])
cues=[*range(3,12),*range(13,17),*range(19,33)]
def keys():
 return [(i,k) for i in cues for k in (range(0,101,1) if i==24 else sorted(set(range(0,101,5))|{17,33,67,83}) if i==23 else range(0,101,5) if i in (5,7,10,11,15,21,32)else (0,25,50,75,100))]
def fraction(i,k):
 # The four extra labels for cue 23 denote exact landings, distinct from the 5% stride.
 return {17:1/6,33:2/6,67:4/6,83:5/6}.get(k,k/100) if i==23 else k/100
def score():
 return ''.join(row(j,i,round(t*240),3*(i-3)+t*3,t) for j,(i,k) in enumerate(keys()) for t in [fraction(i,k)]).encode()
def extra():
 pack=(R/locate('Unity','011/Walk_A.fbx')[0]).parents[2]
 files=[pack/'Texture/City Atlas Map.png',pack/'Unity FBX/Animations/Idle_A.fbx']
 files+=[pack/f'Unity FBX/Animations/Walk_{k}.fbx'for k in 'ABC']
 files+=[pack/f'Unity FBX/Characters/Character_{v}_1_1.fbx'for v in (1,3,6,8,10,11)]
 files+=[R/locate('Unity','011/Jump_B_Full.fbx')[0]]
 files+=[R/locate('Unity','012/'+name+'.fbx')[0] for name in ('EA_Env_Bridge_01a','EA_Wehicule_Boat_01a','EA_Rock_01a','EA_Arch _Crate_01a')]
 files+=[Path(str(f)+'.meta')for f in files if f.suffix=='.fbx']
 return {f.relative_to(R).as_posix():sha(f) for f in files}
def result(d,config):
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+f' {len(keys())} frames'
 mesh=(d/'mesh.txt').read_text('utf-8-sig').splitlines()
 assert len(mesh)==11
 with (d/'trace.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 assert len(rows)==len(keys())
 for r,t in zip(rows,score().decode().splitlines(),strict=True):
  v=json.loads(t)
  assert all(int(r[k])==v[k]for k in ('frame','cue','mode','queries','local'))
  assert int(r['guests'])==len(v['actors']) and abs(float(r['fraction'])-v['t'])<.0001
  assert float(r['contact'])<.0001
  assert int(r['walking'])==sum(not a['idle'] for a in v['actors'])
  if any(a['kind'] in (1,2)for a in v['actors']):assert .08<float(r['grip'])<1.2,r
  assert -.2<float(r['deck'])<.9
 hashes={}
 from PIL import ImageDraw
 sheet=Image.new('RGB',(254*5,275*len(cues)),0);dr=ImageDraw.Draw(sheet)
 for j,(i,k) in enumerate(keys()):
  name=f'{j:04}.png';f=d/name
  with Image.open(f) as im:
   assert im.size==(1080,1080) and max(x[1]-x[0] for x in im.getextrema())>80
   if k%25==0:
    x,y=(k//25)*254,275*cues.index(i)
    sheet.paste(im.resize((252,252),Image.Resampling.LANCZOS),(x,y))
    dr.text((x+14,y+253),f'{i:02}    {k:03}%')
  hashes[name]=sha(f)
 assert len(hashes)==len(list(d.glob('*.png')))==len(keys())
 name=Q/'022'/('contact-'+d.name+'.jpg')
 sheet.save(name,quality=94)
 record=dict(inputs=config,trace=sha(d/'trace.csv'),mesh=mesh,capture=d.as_posix(),frames=hashes,sheet=sha(name),approved=False)
 store(Q/'022'/('sample-'+d.name+'.json'),record)
 print(d,len(hashes),mesh,sha(name))
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'022').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot022-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot022-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-022'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'022'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot022.id').write_bytes(key.encode())
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogQuarry022.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG022_FILM="0"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
