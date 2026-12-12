from base import *
import numpy as np,soundfile as sf
from PIL import Image
def stamp(f):
 ms=round(f*1000/60);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
def prepare(k):
 ep=episodes[k];track=[];n=0
 if k=='04':ep['bot']='등만 보일까?'
 d=O/k;d.mkdir(exist_ok=True)
 for i,c in enumerate(ep['cues']):
  file=A/c.get('subdir','')/(c['key']+'.wav')
  x,sr=sf.read(file,dtype='float32')
  assert sr==24000 and x.ndim==1
  a=x[:len(x)//960*960].reshape(-1,960)
  assert len(a)>2 and np.isfinite(x).all() and abs(x).max()>.01
  levels=10*np.log10(np.mean(a*a,axis=1)+1e-10)
  active=levels[levels>levels.max()-25];med=float(np.median(active))
  diff=float(np.median(active[len(active)//2:])-np.median(active[:len(active)//2]))
  gain=min(10,max(-10,-21.5-med),-1-20*math.log10(abs(x).max()))
  x=x*10**(gain/20)
  nf=math.ceil(len(x)/400)+(12 if i<len(ep['cues'])-1 else 24)
  if k=='09':nf=60*math.ceil(nf/60)
  track.append(np.pad(x,(0,nf*400-len(x))))
  c.update(start=n,count=nf,source=sha(file),gain=round(gain,2),halfDeltaDb=round(diff,2),samples=len(x))
  n+=nf
 ep['frames']=n
 sf.write(A/(k+'-voice.wav'),np.concatenate(track),24000,subtype='FLOAT')
 for lang in ['ko','en']:
  (d/(lang+'.srt')).write_text(''.join(f"{i+1}\n{stamp(c['start'])} --> {stamp(c['start']+c['count'])}\n{c[lang]}\n\n" for i,c in enumerate(ep['cues'])),'utf8')
 save(H/f'timeline-{k}.json',ep)
 print(k,n,n/60,[(c['key'],c['gain'],c['halfDeltaDb']) for c in ep['cues'] if abs(c['gain'])>6 or c['halfDeltaDb']<-5])
def shots():
 for k in episodes:
  for i,c in enumerate(read(H/f'timeline-{k}.json')['cues']):
   yield dict(ep=int(k),i=i,start=c['start'],count=c['count'],t=c['start']/60)
def capture(pilot):
 job=dict(shots=[a for a in shots() if not pilot or a['ep'] in (1,2,3,4,6,8,12)],pilot=pilot)
 save(W/'job.json',job)
 folder=W/('pilot3' if pilot else 'capture')
 log=W/('unity-pilot3b.log' if pilot else 'unity.log')
 assert not (folder/'done.txt').exists()
 with reserve('unity-capture'):
  ref=H/'DevTwelveCapture.cs.txt';dst=R/'unity/VideoEditing/Assets/Editor/DevTwelveCapture.cs'
  assert not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
  if pilot and dst.exists() and sha(dst)=='8ff5d6664dcd30b46387dee7b8702b59392fe271a0259088b093a7f7a38f5701' and sha(dst)!=sha(ref):
   (W/'original-pilot-destination.cs.txt').write_bytes(dst.read_bytes());dst.write_bytes(ref.read_bytes())
  if not dst.exists():dst.write_bytes(ref.read_bytes())
  assert sha(dst)==sha(ref)
  setup=subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1'])
  cache=json.loads(setup)['unityGiCache']
  r=subprocess.run(['C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Unity.exe','-batchmode','-quit','-projectPath',str(R/'unity/VideoEditing'),'-executeMethod','DevTwelveCapture.Run','-giCustomCacheLocation',cache,'-logFile',str(log)])
  assert r.returncode==0 and (folder/'done.txt').exists(),(r.returncode,log)
 count=sum(1 if pilot else s['count'] for s in job['shots'])
 assert len(list(folder.glob('*.jpg')))==count
 save(H/('pilot3.json' if pilot else 'capture.json'),dict(unity=(folder/'done.txt').read_text(),frames=count,trace=sha(folder/'trace.csv'),job=job,code=sha(R/'unity/VideoEditing/Assets/Editor/DevTwelveCapture.cs')))
 sheet=Image.new('RGB',(6*186,math.ceil(len(job['shots'])/6)*186))
 for j,s in enumerate(job['shots']):
  f=folder/("%s-%05d.jpg"%(s['ep'],s['start']+s['count']//2))
  with Image.open(f) as pic:sheet.paste(pic.resize((184,184)),((j%6)*186,j//6*186))
 sheet.save(Q/(folder.name+'.jpg'),quality=92)
 print('captured',count)
if __name__=='__main__':
 if sys.argv[1]=='prep':
  for k in sys.argv[2:] or episodes:prepare(k)
 elif sys.argv[1]=='wait':
  for _ in range(180):
   if (H/'voice-proof.json').exists() and not (W/'worker.json').exists():break
   time.sleep(5)
  assert (H/'voice-proof.json').exists()
  for k in episodes:prepare(k)
  capture(True)
 else:capture(sys.argv[1]=='pilot')
