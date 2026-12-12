"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue019 import *
import pilot019,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogRace019.cs'
def build():
 tr=read(P/'trials/019.json');p=read(planpath(19));bridge=read(Q/'019/pilot.json')
 assert tr['config']['plan']==p['priorPlanSha']==bridge['originalPilotPlan']==sha(P/'drafts/019-preflight.json')
 assert tr['pilotSha']==sha(Q/'019/pilot.json') and bridge['planSha']==sha(planpath(19))
 assert sha(Q/'019'/tr['proof'])==tr['sha256']=='1b78cb16c50aae1ffb8d40cc7af8a5017a2534aa22d08a44325c48c89f5333a7'
 assert read(Q/'019'/tr['proof'])['inputs']==tr['config']
 assert [(l['id'],l['shot'])for l in p['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/019-preflight.json')['lines']]
 assert read(P/'fixtures/019-timing.json')==dict(read(P/'drafts/019-timing-preflight.json'),plan=sha(planpath(19)))
 cfg=pilot019.inputs()
 assert cfg==dict(tr['config'],plan=cfg['plan'],fixture=cfg['fixture'])
 assert all(sha(editor/k)==h for k,h in cfg['files'].items())
 return destination.read_bytes()
def validate_output(folder,inputs,job):
 assert (folder/'done.txt').read_text('utf8').strip()==inputs['pilot']['environment']['version']+' '+str(job['engineFrames'])+' frames'
 seq=(W/job['score']).read_text('utf8').splitlines()
 with (folder/'trace.csv').open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
 assert len(seq)==len(r)==job['engineFrames']==len(list(folder.glob('*.jpg')))
 def at(i):return [v for v in r if v['cue']==str(i)]
 assert all(int(v['mode'])==int(next(q for q in job['cues'] if q['id']==int(v['cue']))['shot'][1:]) for v in r)
 for i,desired in [(6,(61,31)),(23,(61,51)),(26,(61,31))]:
  lane=at(i)
  unique=tuple(len(set(q[k] for q in lane)) for k in ['first','second'])
  times=[int(float(q['extra'])) for q in lane]
  assert unique==desired and times[times.index(1)-1:times.index(1)+60]==list(range(61))
 assert all(float(v['first'])==0 and abs(float(v['extra'])-4.1666667)<.001 for v in at(19))
 assert all(v['first']==v['second'] for v in at(28)+at(29))
 assert all(float(v['first'])==11/30 for v in at(28)+at(29) if v['extra']=='1')
 assert (folder/'mesh.txt').read_text('utf8').splitlines()==read(Q/'019'/read(P/'trials/019.json')['proof'])['mesh']
 from PIL import ImageDraw
 hashes={};last=None;same=0;pairs=[]
 for text,row in zip(seq,r,strict=True):
  assert ','.join(row.values())==text
  num=int(row['frame']);name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  same+=int(hashes[name]==last);last=hashes[name]
 for i in [6,9,12,16,18,20,23,26,28,29]:
  q=at(i)
  if i==6:
   start=next(j for j,z in enumerate(q) if z['extra']=='1')
   assert q[start]['second']==q[start-1]['second'] and q[start]['first']!=q[start-1]['first']
   pairs.extend([[q[start-1],q[start]],[q[start],q[start+1]]])
  elif i==16:pairs.append([q[-1],at(17)[0]])
  elif i==29:
   j=next(j for j,z in enumerate(q) if z['extra']=='0')
   pairs.extend([[q[j-1],q[j]],[q[j],q[-1]]])
  else:pairs.append([q[0],q[-1]])
 assert len(pairs)==12
 sheet=Image.new('RGB',(246*4,269*((len(pairs)+1)//2)),0);draw=ImageDraw.Draw(sheet)
 for j,pair in enumerate(pairs):
  for k,v in enumerate(pair):
   num=int(v['frame']);x=(j%2*2+k)*246;y=j//2*269
   with Image.open(folder/f'{num:06}.jpg') as im:sheet.paste(im.resize((244,244),Image.Resampling.LANCZOS),(x,y))
   draw.text((x+8,y+246),v['cue']+'    '+str(num))
 sheetpath=Q/'019'/(folder.name+'.jpg');sheet.save(sheetpath,quality=97)
 store(Q/'019'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=same,changes=[[a['frame'],b['frame']] for a,b in pairs],sheetSha=sha(sheetpath),visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same,len(pairs))
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'019'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 code=build()
 config=dict(pilot=pilot019.inputs(),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film019-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film019-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-019'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert pilot019.inputs()==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film019.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogRace019.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG019_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
