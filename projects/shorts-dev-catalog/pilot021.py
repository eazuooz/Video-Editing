"""Test pickup authority, prediction, paired movements, shared draws and delayed turns in Unity before narration lock."""
from decisions import *
from PIL import Image
import csv,numpy as np
editor=R/unity/'Assets/Editor'
names=('CatalogCourier021.cs',)
def inputs():
 env=inventory();plan=read((P/'drafts/021-framing.json'))
 frame=read(P/'trials/021-framing.json')
 assert frame['draftSha']==sha(P/'drafts/021-framing.json')
 assert frame['sha256']==sha(Q/'021'/frame['receipt'])
 assert sha(P/'CatalogMarket018.cs.txt')=='fb6e4f751e226cc96464f06e53495f2d541aa7ee17fa3f09d215857628fab4ea'
 assert dataset()['turns']['late'][2]==[2,2,False]
 checked=check(21,plan,env)
 assert all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 return dict(framing=sha(P/'trials/021-framing.json'),motionModel=sha(P/'trials/021-couriers.json'),actorLibrary=sha(P/'CatalogMarket018.cs.txt'),poses=sha(P/'pose021.py'),fixture=sha(P/'couriers021.py'),materials=extra(),files={name:sha(P/(name+'.txt')) for name in names},shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k) for x in checked for k in x['assets']},plan=sha((P/'drafts/021-framing.json')),score=hashlib.sha256(score()).hexdigest(),fps=60,resolution=[1080,1080])
from pose021 import row,dataset
from functools import lru_cache
cues=[*range(3,18),*range(20,30),32,33,34]
def keys():
 return [(i,k) for i in cues for k in (0,25,50,75,100)]
def score():
 return ''.join(row(j,i,int(k*2.4),3*(i-3)+k*.03,k/100) for j,(i,k) in enumerate(keys())).encode()
def extra():
 pack=(R/locate('Unity','011/Walk_A.fbx')[0]).parents[2]
 files=[pack/'Texture/City Atlas Map.png',pack/'Unity FBX/Animations/Idle_A.fbx']
 files+=[pack/f'Unity FBX/Animations/Walk_{k}.fbx'for k in 'ABC']
 files+=[pack/f'Unity FBX/Characters/Character_{v}_1_1.fbx'for v in (1,3,6,8,10,11)]
 files+=[Path(str(f)+'.meta')for f in files if f.suffix=='.fbx']
 return {f.relative_to(R).as_posix():sha(f) for f in files}
def result(d,config):
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+f' {len(keys())} frames'
 mesh=(d/'mesh.txt').read_text('utf-8-sig').splitlines()
 assert len(mesh)==6
 with (d/'trace.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 assert len(rows)==len(keys())
 for r,t in zip(rows,score().decode().splitlines(),strict=True):
  v=json.loads(t)
  assert all(int(r[k])==v[k]for k in ('frame','cue','mode','queries','local'))
  assert int(r['guests'])==(400 if v['mode']==3 else len(v['actors'])) and abs(float(r['fraction'])-v['t'])<.0001
  assert float(r['contact'])<.0001
  if v['mode']==3:assert int(r['low'])==400 and int(r['walking'])==400*v['state'][3]
  else:assert int(r['walking'])==sum(not a['idle'] for a in v['actors'])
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
 name=Q/'021'/('contact-'+d.name+'.jpg')
 sheet.save(name,quality=94)
 record=dict(inputs=config,trace=sha(d/'trace.csv'),mesh=mesh,capture=d.as_posix(),frames=hashes,sheet=sha(name),approved=False)
 store(Q/'021'/('sample-'+d.name+'.json'),record)
 print(d,len(hashes),mesh,sha(name))
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'021').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot021-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot021-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-021'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'021'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot021.id').write_bytes(key.encode())
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogCourier021.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG021_FILM="0"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
