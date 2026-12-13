"""Native lens, tracking, exposure and roadside camera tests, before the recording lock."""
from decisions import *
from PIL import Image,ImageDraw
import csv,numpy as np
from gates023 import test,position,camera,leave,smooth,streak
editor=R/unity/'Assets/Editor'
names=('CatalogLens023.cs',)
def inputs():
 env=inventory();draft=P/'drafts/023-framing.json'
 checked=check(23,read(draft),env)
 framing=P/'trials/023-framing.json';spec=read(framing)
 assert sha(framing)=='c924d97d48a6bd6a6aa078216fe931fc31e23217209554d8858ae7c1ca14151a'
 assert spec['draftSha']==sha(draft) and sha(Q/'023'/spec['receipt'])==spec['sha256']
 assert len(checked)==5 and all(x['inputsFound'] and x['engine']=='Unity' for x in checked)
 shader=sha(editor/'DevSpatial.shader')
 assert shader=='91c07e178828f65ef30f19e9b587a6ea7968aff9d9389dab3bd6686cdf609edd'
 testdata=read(P/'trials/023-input.json')['experiment']
 assert testdata['source']==sha(P/'gates023.py') and testdata['metrics']==test() and testdata['sha256']==sha(W/testdata['file'])
 return dict(physics=testdata['source'],framing=sha(framing),files={name:sha(P/(name+'.txt'))for name in names},shader=shader,environment=env['Unity'],urp=read(R/unity/'Packages/manifest.json')['dependencies']['com.unity.render-pipelines.universal'],assets={k:sha(R/k)for x in checked for k in x['assets']},plan=sha(draft),score=hashlib.sha256(score()).hexdigest(),fps=60,resolution=[1080,1080])
def view(shot,tick,kind):
 z=position(tick);lens=z-6;mode=0;fov=60
 if shot==1:fov=(38,75)[kind]
 if shot==2:lens=camera(tick,'pull');mode=kind
 if shot==3:
  z=leave(tick);lens=camera(tick,('instant','delay')[kind])
  if kind:fov+=15*smooth((tick-180)/30)
 if shot==4:fov=75
 if shot==5:mode=2*kind
 return (shot,tick,mode,z,lens,fov)
def records():
 seq=[]
 for shot,ticks in [(1,[0,1,12,20,28,29,30,31,42,59,60,61]),(2,[0,60,68,75,82,90,120]),(3,[0,12,30,60,72,90,120,150,180,195,210]),(5,[0,9,16,17,23,27,30,34,40,43,44,52,60])]:
  for t in ticks:
   for k in (0,1):seq.append(view(shot,t,k))
 for t in range(0,60,4):
  for v in streak(t):seq.append(view(4,v,0))
 assert len(seq)==191
 return seq
def score():
 return ''.join((','.join(str(a)for a in (j,*vals))+'\n') for j,vals in enumerate(records())).encode()
def result(d,config):
 seq=records();assert sha(d.with_suffix('.csv'))==config['score']
 assert (d/'done.txt').read_text('utf8').strip()==config['environment']['version']+f' {len(seq)} frames'
 mesh=(d/'mesh.txt').read_text('utf8').splitlines()
 assert len(mesh)==1
 vertices,tri,wheels,length,width,height,diameter=map(float,mesh[0].split(','))
 assert vertices>128 and tri>100 and wheels==4 and abs(length-3.6)<.001 and 0<diameter<height<length and width<length
 with (d/'trace.csv').open(encoding='utf-8-sig')as f:trace=list(csv.reader(f))[1:]
 assert len(seq)==len(trace)==len(list(d.glob('*.png')))
 hashes={};pics=[]
 for j,(row,v)in enumerate(zip(trace,seq,strict=True)):
  assert [float(col)for col in row]==[j,*v]
  f=d/f'{j:04}.png'
  hashes[f.name]=sha(f)
  with Image.open(f)as img:
   assert img.size==(1080,1080)
   pics.append(img.convert('RGB').resize((235,235),Image.Resampling.LANCZOS))
 assert len(set(hashes.values()))>=160
 selected=[0,1,4,5,8,9,12,13,26,27,32,33,34,35,38,39,44,45,48,49,52,53,58,59,61,67,73,79,85]
 root=Q/'023'
 sheet=Image.new('RGB',(5*238,6*260),'#102234');draw=ImageDraw.Draw(sheet)
 for l,j in enumerate(selected):
  x=l%5*238;y=l//5*260;sheet.paste(pics[j],(x,y))
  m,t,k,z,c,a=seq[j];draw.text((x+6,y+238),f'{j}  D{m}  t{t}  {a}deg  {z-c:.1f}m')
 dest=root/(d.name+'.jpg');sheet.save(dest,quality=97)
 # Compare the actual sharp and integrated images and measure near-road changes.
 frames=[]
 for i in range(15):
  j=86+i*7
  def load(index):
   with Image.open(d/f'{index:04}.png')as im:return np.array(im,dtype=np.float32)
  sharp=load(j);blur=sum(load(j+k)for k in range(7))/7
  assert len(set(hashes[f'{j+k:04}.png']for k in range(7)))==7
  delta=np.abs(sharp-blur)
  frames.append(dict(tick=i*4,near=round(float(delta[600:910,20:276].mean()),3),body=round(float(delta[660:845,488:592].mean()),3)))
  if i==6:
   comparison=Image.new('RGB',(1080,540))
   for side,pic in enumerate([sharp,blur]):comparison.paste(Image.fromarray(np.rint(pic).astype('uint8')).resize((540,540),Image.Resampling.LANCZOS),(side*540,0))
   pair=root/(d.name+'-exposure.png');comparison.save(pair)
 report=dict(inputs=config,capture=d.as_posix(),folder=d.as_posix(),trace=sha(d/'trace.csv'),mesh=mesh,frames=hashes,sheetSha=sha(dest),exposure=frames,pair=sha(pair),sample=selected,final=False)
 out=root/(d.name+'.json');store(out,report)
 print(out,sha(out),'new images',len(set(hashes.values())),frames[6])
def install(config):
 for name,h in config['files'].items():
  target=editor/name;src=P/(name+'.txt')
  assert sha(src)==h
  if target.exists() and sha(target)!=h:
   prior=sha(target)
   assert any(prior==read(f)['files'][name] for f in (Q/'023').glob('attempt-*.json'))
   backup=W/(prior+'.txt')
   if not backup.exists():backup.write_bytes(target.read_bytes())
   assert sha(backup)==prior==sha(target)
   target.write_bytes(src.read_bytes())
  if not target.exists():
   with target.open('xb') as f:f.write(src.read_bytes())
  assert sha(target)==h
def main():
 disk();g=guard();ticket=g.SingleWorker(W/'pilot023-worker.json');ticket.acquire()
 try:
  config=inputs();key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
  d=W/('pilot023-'+key);log=d.with_suffix('.log')
  if (d/'done.txt').exists():return result(d,config)
  assert not d.exists() and not log.exists(),'Preserve earlier attempt'
  print('Pilot identity',key,flush=True)
  with reserve('unity-pilot-023'):
   assert inputs()==config and not (R/unity/'Temp/UnityLockfile').exists() and not d.exists() and not log.exists()
   install(config);store(Q/'023'/('attempt-'+key+'.json'),config)
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   (W/'pilot023.id').write_bytes(key.encode())
   with d.with_suffix('.csv').open('xb')as f:f.write(score())
   proc=subprocess.Popen([config['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogLens023.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG023_FILM="0"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
  assert inputs()==config and all(sha(editor/k)==h for k,h in config['files'].items())
  result(d,config)
 finally:ticket.close()
if __name__=='__main__':main()
