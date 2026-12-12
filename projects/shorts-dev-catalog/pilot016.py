"""Capture courier rotation, obstruction, swapping and restoration at key animation instants."""
from decisions import *
from PIL import Image
import csv,numpy as np
editor=R/unity/'Assets/Editor'
names=('CatalogCourier016.cs',)
def inputs():
 env=inventory();plan=read(planpath(16))
 checked=check(16,plan,env)
 assert all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 return dict(files={name:sha(P/(name+'.txt')) for name in names},shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k) for x in checked for k in x['assets']},plan=sha(planpath(16)),score=hashlib.sha256(score()).hexdigest(),fps=60,resolution=[1080,1080])
cues=[3,4,5,6,7,8,9,12,13,14,15,18,19,20,21,22,23]
from pose016 import pose,test
from functools import lru_cache
@lru_cache(None)
def keys():
 return [(i,k) for i in cues for k in sorted({0,25,50,75,100}|{
  4:{85},7:{47},8:{65,66},12:{44,45},14:{52,53,94,95},15:{26,27,42,43},18:{47,48,69,70},19:{60,72,73},20:{58,59},22:{60,61},23:{12,13,58,59}
 }.get(i,set()))]
def row(n,i,local,sec,t):
 def params(p):
  return [p['turn'],p['cap'],p['lift'],p['crown'],p['sides'],int(p['style']=='curly'),p['longEars'],p['artificial']]
 a=pose(i,t,-1);b=pose(i,t,1)
 return ','.join(map(str,[n,i,local,sec,t,a['comparison'],a['choices'],*params(a),*params(b)]))+'\n'
def score():
 assert test()==read(P/'fixtures/016-poses.json')
 return ''.join(row(j,i,k,i*3+k*.03,k/100) for j,(i,k) in enumerate(keys())).encode()
def result(d,config):
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+f' {len(keys())} frames'
 mesh=(d/'mesh.txt').read_text('utf8').splitlines()
 assert int(mesh[1])>=151 and int(mesh[2])>=300 and int(mesh[3]) in (-1,1)
 with (d/'trace.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 assert len(rows)==len(keys())
 for r,t in zip(rows,score().decode().splitlines(),strict=True):assert ','.join(r.values())==t
 hashes={};stats={}
 from PIL import ImageDraw
 sheet=Image.new('RGB',(202*5,224*len(cues)),0);dr=ImageDraw.Draw(sheet)
 for j,(i,k) in enumerate(keys()):
  name=f'{j:04}.png';f=d/name
  with Image.open(f) as im:
   assert im.size==(1080,1080) and max(x[1]-x[0] for x in im.getextrema())>80
   arr=np.asarray(im,dtype=np.int16);r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
   teal=(r<90)&(g>110)&(b>110)&(g-r>80)&(abs(g-b)<60)
   ginger=(r>115)&(g<145)&(r-g>60)&(b<98)
   stats[f'{i}.{k:03}']=[int(z[:,sl].sum()) for sl in (slice(0,540),slice(540,1080)) for z in (teal,ginger)]
   if k%25==0:
    x,y=(k//25)*202,224*cues.index(i)
    sheet.paste(im.resize((200,200),Image.Resampling.LANCZOS),(x,y))
    dr.text((x+14,y+201),f'{i:02}    {k:03}%')
  hashes[name]=sha(f)
 assert len(hashes)==len(list(d.glob('*.png')))==len(keys())
 name=Q/'016'/('contact-'+d.name+'.jpg')
 sheet.save(name,quality=94)
 record=dict(inputs=config,trace=sha(d/'trace.csv'),mesh=mesh,capture=d.as_posix(),frames=hashes,tealAndGinger=stats,sheet=sha(name),approved=False)
 store(Q/'016'/('sample-'+d.name+'.json'),record)
 print(d,len(hashes),mesh,sha(name))
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'016').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot016-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot016-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-016'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'016'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot016.id').write_bytes(key.encode())
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogCourier016.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG016_FILM="0"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
