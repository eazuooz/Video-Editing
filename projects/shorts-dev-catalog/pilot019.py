"""Test the track, integer coordinates, crossing, frame pacing and input delay before voice lock."""
from decisions import *
from PIL import Image
import csv,numpy as np
editor=R/unity/'Assets/Editor'
names=('CatalogRace019.cs',)
def inputs():
 env=inventory();plan=read(planpath(19))
 checked=check(19,plan,env)
 assert all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 return dict(poses=sha(P/'pose019.py'),fixture=sha(P/'fixtures/019-timing.json'),files={name:sha(P/(name+'.txt')) for name in names},shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k) for x in checked for k in x['assets']},plan=sha(planpath(19)),score=hashlib.sha256(score()).hexdigest(),fps=60,resolution=[1080,1080])
from pose019 import row,exercise,fixture
from functools import lru_cache
cues=[6,9,12,16,17,18,20,23,26,29]
@lru_cache(None)
def keys():
 return [(i,k) for i in cues for k in sorted({0,25,50,75,100}|{6:{14,15},18:{57},20:{31},29:{16,19,32,33,34,35}}.get(i,set()))]
def score():
 assert exercise() and fixture()==read(P/'fixtures/019-timing.json')
 return ''.join(row(j,i,k,i*3+k*.03,k/100) for j,(i,k) in enumerate(keys())).encode()
def result(d,config):
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+f' {len(keys())} frames'
 mesh=(d/'mesh.txt').read_text('utf8').splitlines()
 assert len(mesh)==2
 for model in mesh:
  v,t,wheels,length,width,height,wheel=map(float,model.split(','))
  assert v>128 and t>100 and wheels==4 and abs(length-3.6)<.001 and 0<wheel<height<length and width<length
 with (d/'trace.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 assert len(rows)==len(keys())
 for r,t in zip(rows,score().decode().splitlines(),strict=True):assert ','.join(r.values())==t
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
 name=Q/'019'/('contact-'+d.name+'.jpg')
 sheet.save(name,quality=94)
 record=dict(inputs=config,trace=sha(d/'trace.csv'),mesh=mesh,capture=d.as_posix(),frames=hashes,sheet=sha(name),approved=False)
 store(Q/'019'/('sample-'+d.name+'.json'),record)
 print(d,len(hashes),mesh,sha(name))
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'019').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot019-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot019-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-019'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'019'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot019.id').write_bytes(key.encode())
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogRace019.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG019_FILM="0"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
