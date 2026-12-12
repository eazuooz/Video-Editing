"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue018 import *
import pilot018,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogMarket018.cs'
def build():
 tr=read(P/'trials/018.json');p=read(planpath(18));bridge=read(Q/'018/pilot.json')
 assert tr['config']['plan']==p['priorPlanSha']==bridge['originalPilotPlan']==sha(P/'drafts/018-preflight.json')
 assert tr['pilotSha']==sha(Q/'018/pilot.json') and bridge['planSha']==sha(planpath(18))
 assert sha(Q/'018'/tr['proof'])==tr['sha256']=='23224499587fe2b812bc6e53267fb777c3ec60be81ef1eaacf453d2f1ec6a1e8'
 assert read(Q/'018'/tr['proof'])['inputs']==tr['config']
 assert [(l['id'],l['shot'])for l in p['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/018-preflight.json')['lines']]
 cfg=pilot018.inputs()
 assert cfg==tr['config']
 assert all(sha(editor/k)==h for k,h in cfg['files'].items())
 return destination.read_bytes()
def validate_output(folder,inputs,job):
 assert (folder/'done.txt').read_text('utf8').strip()==inputs['pilot']['environment']['version']+' '+str(job['engineFrames'])+' frames'
 seq=(W/job['score']).read_text('utf8').splitlines()
 with (folder/'trace.csv').open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
 assert len(seq)==len(r)==job['engineFrames']==len(list(folder.glob('*.jpg')))
 def at(i):return [v for v in r if v['cue']==str(i)]
 assert all(int(v['mode'])==int(next(q for q in job['cues'] if q['id']==int(v['cue']))['shot'][1:]) for v in r)
 for i,want in [(6,6000),(9,1000),(10,1000)]:
  values=at(i);assert len(values)>=60
  assert all(int(row['walking'])==int(row['guests'])==100 for row in values)
  assert all(sum(int(row['queries'])for row in values[j:j+60])==want for j in range(0,len(values)-59,60))
 assert {int(row['triangles'])for row in at(8)}=={359653,125322}
 assert all(int(row['low'])==100 for row in at(9)+at(10))
 assert all(0<int(row['low'])<100 for row in at(12))
 assert all(int(row['queries'])==4 for row in at(21)) and all(int(row['queries'])==1 for row in at(23))
 assert (folder/'mesh.txt').read_text('utf-8-sig').splitlines()==read(Q/'018'/read(P/'trials/018.json')['proof'])['mesh']
 from PIL import ImageDraw
 hashes={};last=None;same=0;pairs=[];runs={};static=0;gaps={}
 from itertools import combinations
 from math import dist
 for num,(text,row) in enumerate(zip(seq,r,strict=True)):
  st=json.loads(text)
  assert float(row['contact'])<=.0001 and int(row['frame'])==num
  assert all(int(row[k])==st[k] for k in ('frame','cue','local','mode','queries'))
  assert len(st['actors'])==int(row['guests']) and abs(float(row['fraction'])-st['t'])<.0001
  if st['mode']!=1 and len(st['actors'])>1:
   gap=min(dist((p['x'],p['z']),(q['x'],q['z']))for p,q in combinations(st['actors'],2))
   gaps[row['cue']]=min(gap,gaps.get(row['cue'],999))
   assert gap>1,(num,row['cue'],gap)
  name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  equal=hashes[name]==last;same+=int(equal);last=hashes[name]
  static=static+1 if equal else 0
  runs[row['cue']]=max(static,runs.get(row['cue'],0))
 for i in [3,6,7,8,9,11,12,16,17,18,19,21,22,23,25,26,27,28,29]:
  lane=at(i)
  assert len(lane)==job['cues'][i-1]['count']
  pairs.append([lane[0],lane[-1]])
 assert len(pairs)==19
 sheet=Image.new('RGB',(246*4,269*((len(pairs)+1)//2)),0);draw=ImageDraw.Draw(sheet)
 for j,pair in enumerate(pairs):
  for k,v in enumerate(pair):
   num=int(v['frame']);x=(j%2*2+k)*246;y=j//2*269
   with Image.open(folder/f'{num:06}.jpg') as im:sheet.paste(im.resize((244,244),Image.Resampling.LANCZOS),(x,y))
   draw.text((x+8,y+246),v['cue']+'    '+str(num))
 sheetpath=Q/'018'/(folder.name+'.jpg');sheet.save(sheetpath,quality=97)
 store(Q/'018'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=same,longestByCue=runs,minSpacing=gaps,changes=[[a['frame'],b['frame']] for a,b in pairs],sheetSha=sha(sheetpath),visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same,len(pairs))
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'018'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 code=build()
 config=dict(pilot=dict(pilot018.inputs(),plan=job['plan']),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film018-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film018-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-018'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert dict(pilot018.inputs(),plan=job['plan'])==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film018.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogMarket018.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG018_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
