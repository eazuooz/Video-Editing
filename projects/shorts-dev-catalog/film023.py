"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue023 import *
import pilot023,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogLens023.cs'
def build():
 tr=read(P/'trials/023.json');p=read(planpath(23));bridge=read(Q/'023/pilot.json')
 assert tr['config']['plan']==p['priorPlanSha']==bridge['originalPilotPlan']==sha(P/'drafts/023-framing.json')
 assert tr['pilotSha']==sha(Q/'023/pilot.json') and bridge['planSha']==sha(planpath(23))
 assert sha(Q/'023'/tr['proof'])==tr['sha256']=='43494de07f836856a7ef50475312cccfbbd78d4507d3aa7b3329438aa157fc8d'
 assert read(Q/'023'/tr['proof'])['inputs']==tr['config']
 assert [(l['id'],l['shot'])for l in p['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/023-framing.json')['lines']]
 cfg=pilot023.inputs()
 assert cfg==tr['config']
 assert all(sha(editor/k)==h for k,h in cfg['files'].items())
 return destination.read_bytes()
def check_trail(cue,mode,t,camera):
 # D4 explains trails using the fixed roadside camera from setup 5.
 assert cue['id']==29 and cue['shot']=='D4' and mode in ('trailStudy','trail')
 assert all(row[1]=='5' and row[3]=='2' for row in camera)
 expected=[0,max(0,t-11),max(0,t-7),max(0,t-4),t]
 assert [float(row[2]) for row in camera]==expected
def validate_output(folder,inputs,job):
 total=job['nativeImages']
 assert (folder/'done.txt').read_text('utf8').strip()==inputs['pilot']['environment']['version']+' '+str(total)+' frames'
 seq=(W/job['score']).read_text('utf8').splitlines()
 with (folder/'trace.csv').open(encoding='utf-8-sig') as fp:trace=list(csv.reader(fp))[1:]
 assert len(seq)==len(trace)==total==len(list(folder.glob('*.jpg')))
 assert (folder/'mesh.txt').read_text('utf-8-sig').splitlines()==read(Q/'023'/read(P/'trials/023.json')['proof'])['mesh']
 hashes={};checks={}
 for j,(src,out) in enumerate(zip(seq,trace,strict=True)):
  assert out==src.split(',') and int(out[0])==j
  file=folder/f'{j:06}.jpg'
  with Image.open(file) as im:im.load();assert im.size==(1080,1080)
  hashes[file.name]=sha(file)
 shown=0
 for c in job['cues']:
  if 'views' not in c:continue
  assert len(c['views'])==c['count']
  for mode,t,*ix in c['views']:
   camera=[trace[q] for q in ix]
   if c['id']==29 or mode in ('trailStudy','trail'):
    check_trail(c,mode,t,camera)
    shown+=1
    continue
   assert all(int(v[1])==int(c['shot'][1:])for v in camera)
   if mode=='pair':
    a,b=camera
    assert float(a[2])==float(b[2])==t and a[4]==b[4]
    if a[1]=='1':assert [float(q[6])for q in camera]==[38,75] and a[5]==b[5]
    if a[1]=='2':assert a[5]==b[5] and [q[3]for q in camera]==['0','1']
    if a[1]=='3' and c['id'] in (19,20,21):assert float(b[6])==60
    if a[1]=='5':assert [q[3]for q in camera]==['0','2']
   elif mode=='exposure':
    assert [float(z[2]) for z in camera]==pilot023.streak(t)
   else:assert len(ix)==1 and float(camera[0][2])==t
   shown+=1
  checks[c['id']]=[c['views'][i] for i in (0,c['count']//2,-1)]
 assert shown==job['engineFrames'] and shown+job['gameFrames']==job['frames']
 report=Q/'023'/(folder.name+'.json')
 proof=dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,uniqueImages=len(set(hashes.values())),checks={str(k):v for k,v in checks.items()},shown=shown,visualReview=False,final=False)
 assert not report.exists() or read(report)==proof
 store(report,proof);print('Verified camera samples',report,len(hashes),shown,sha(report))
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'023'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 assert all(sha(audit.parent/f)==v for f,v in read(audit)['files'].items())
 record=read(P/'trials/023-voice-gate.json')
 assert record['plan']==job['plan'] and record['voice']==job['voice'] and record['audit']==sha(audit)
 assert record['reviewed']==list(range(1,36)) and record['holds']==[] and record['timing']==sha(p)
 code=build()
 config=dict(pilot=dict(pilot023.inputs(),plan=job['plan']),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film023-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film023-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-023'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert dict(pilot023.inputs(),plan=job['plan'])==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film023.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogLens023.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG023_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
