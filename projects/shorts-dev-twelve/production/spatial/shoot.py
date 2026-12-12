from prep import *
import shutil
def shoot(dest,pilot):
 assert dest.isalnum()
 capture=W/dest;log=W/(dest+'.log')
 job=dict(shots=list(shots()),pilot=pilot,dest=dest)
 assert not capture.exists()
 code={}
 with reserve('unity-capture'):
  assert not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
  save(W/'job.json',job)
  for ext in ['cs','shader']:
   src=Z/('DevSpatial.'+ext+'.txt');dst=R/'unity/VideoEditing/Assets/Editor'/('DevSpatial.'+ext)
   if dst.exists() and sha(dst)!=sha(src):
    known=[read(q)['code'][ext] for q in Z.glob('pilot*.json')]
    assert sha(dst) in known
    shutil.copyfile(dst,W/(sha(dst)+'.'+ext))
    dst.write_bytes(src.read_bytes())
   if not dst.exists():dst.write_bytes(src.read_bytes())
   assert sha(dst)==sha(src)
   code[ext]=sha(src)
  cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v3']))['unityGiCache']
  r=subprocess.run(['C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Unity.exe','-batchmode','-quit','-projectPath',str(R/'unity/VideoEditing'),'-executeMethod','DevSpatial.Run','-giCustomCacheLocation',cache,'-logFile',str(log)])
  assert r.returncode==0 and (capture/'done.txt').exists(),(r.returncode,log)
 count=sum(1 if pilot else s['count'] for s in job['shots'])
 assert len(list(capture.glob('*.jpg')))==count
 save(Z/(dest+'.json'),dict(unity=(capture/'done.txt').read_text(),frames=count,trace=sha(capture/'trace.csv'),job=job,code=code))
 for k in book:
  subset=[s for s in job['shots'] if s['ep']==int(k)]
  sheet=Image.new('RGB',(5*225,math.ceil(len(subset)/5)*225))
  for j,s in enumerate(subset):
   f=capture/("%s-%05d.jpg"%(s['ep'],s['start']+s['count']//2))
   with Image.open(f) as pic:sheet.paste(pic.resize((222,222)),((j%5)*225,j//5*225))
  sheet.save(Q/(dest+'-'+k+'.jpg'),quality=92)
 print('captured',count)
if __name__=='__main__':
 name=sys.argv[1]
 if 'awaitvoice' in sys.argv:
  while not (Z/'voice.json').exists() or (W/'worker.json').exists():time.sleep(4)
  for k in book:prep(k)
 shoot(name,name.startswith('pilot'))
