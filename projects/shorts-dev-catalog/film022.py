"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue022 import *
import pilot022,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogQuarry022.cs'
def build():
 tr=read(P/'trials/022.json');p=read(planpath(22));bridge=read(Q/'022/pilot.json')
 assert tr['config']['plan']==p['priorPlanSha']==bridge['originalPilotPlan']==sha(P/'drafts/022-framing.json')
 assert tr['pilotSha']==sha(Q/'022/pilot.json') and bridge['planSha']==sha(planpath(22))
 assert sha(Q/'022'/tr['proof'])==tr['sha256']=='396fd5f91aa6d7c345914b2cce862c7ffa54d0ab5876f4728e1463fa2eb8abdc'
 assert read(Q/'022'/tr['proof'])['inputs']==tr['config']
 assert [(l['id'],l['shot'])for l in p['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/022-framing.json')['lines']]
 cfg=pilot022.inputs()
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
 samples=[json.loads(row) for row in seq]
 assert [v['state'][2] for v in samples if v['cue']==23 and v['state'][2]>=0]==list(range(7))
 assert all(v['state'][1::4]==[5,10] and v['state'][3::4]==[0,0] for v in samples if v['cue']==8)
 assert all(v['state'][1::4]==[6,6] and v['state'][2::4]==[0,3] for v in samples if v['cue'] in (30,31))
 assert all(v['state'][1:3]==[2,0] and v['state'][4]<0 and not v['state'][5] for v in samples if v['cue']==15)
 assert all(v['state'][1]==5 for v in samples if v['cue']==24 and v['actors'][0]['kind']==4)
 assert len(at(24))>101
 assert (folder/'mesh.txt').read_text('utf-8-sig').splitlines()==read(Q/'022'/read(P/'trials/022.json')['proof'])['mesh']
 from PIL import ImageDraw
 hashes={};last=None;same=0;pairs=[];runs={};static=0;gaps={}
 from itertools import combinations
 from math import dist
 for num,(text,row) in enumerate(zip(seq,r,strict=True)):
  st=json.loads(text)
  assert float(row['contact'])<=.0001 and int(row['frame'])==num
  assert all(int(row[k])==st[k] for k in ('frame','cue','local','mode','queries'))
  assert len(st['actors'])==int(row['guests']) and abs(float(row['fraction'])-st['t'])<.0001
  assert int(row['walking'])==sum(not u['idle']for u in st['actors'])
  assert -.2<float(row['deck'])<.9
  if any(a['kind'] in (1,2)for a in st['actors']):assert .08<float(row['grip'])<1.2
  if st['mode'] in (1,5):
   for j,actor in enumerate(st['actors']):
    assert st['state'][4*j]+st['state'][4*j+1]+actor['load']==10
    assert st['state'][4*j+3]==actor['load']
  if len(st['actors'])>1:
   gap=min(dist((p['x'],p['z']),(q['x'],q['z']))for p,q in combinations(st['actors'],2))
   gaps[row['cue']]=min(gap,gaps.get(row['cue'],999))
   assert gap>1,(num,row['cue'],gap)
  name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  equal=hashes[name]==last;same+=int(equal);last=hashes[name]
  static=static+1 if equal else 0
  runs[row['cue']]=max(static,runs.get(row['cue'],0))
 for i in pilot022.cues:
  lane=at(i)
  assert len(lane)==job['cues'][i-1]['count']
  pairs.append([lane[0],lane[-1]])
 assert len(pairs)==27
 sheet=Image.new('RGB',(246*4,269*((len(pairs)+1)//2)),0);draw=ImageDraw.Draw(sheet)
 for j,pair in enumerate(pairs):
  for k,v in enumerate(pair):
   num=int(v['frame']);x=(j%2*2+k)*246;y=j//2*269
   with Image.open(folder/f'{num:06}.jpg') as im:sheet.paste(im.resize((244,244),Image.Resampling.LANCZOS),(x,y))
   draw.text((x+8,y+246),v['cue']+'    '+str(num))
 sheetpath=Q/'022'/(folder.name+'.jpg');sheet.save(sheetpath,quality=97)
 store(Q/'022'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=same,longestByCue=runs,minSpacing=gaps,changes=[[a['frame'],b['frame']] for a,b in pairs],sheetSha=sha(sheetpath),visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same,len(pairs))
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'022'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 assert all(sha(audit.parent/f)==v for f,v in read(audit)['files'].items())
 record=read(P/'trials/022-voice-gate.json')
 assert record['plan']==job['plan'] and record['voice']==job['voice'] and record['audit']==sha(audit)
 assert record['reviewed']==list(range(1,35)) and record['holds']==[] and record['timing']==sha(p)
 code=build()
 config=dict(pilot=dict(pilot022.inputs(),plan=job['plan']),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film022-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film022-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-022'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert dict(pilot022.inputs(),plan=job['plan'])==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film022.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogQuarry022.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG022_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
