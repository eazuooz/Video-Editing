"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue015 import *
import pilot015,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogForest015.cs'
def build():
 cfg=pilot015.inputs()
 tr=read(P/'trials/015.json');bridge=read(Q/'015/pilot.json');p=read(planpath(15))
 assert cfg['plan']==bridge['planSha']==sha(planpath(15))
 assert tr['config']['plan']==p['priorPlanSha']==bridge['originalPilotPlan']==sha(P/'drafts/015-preflight.json')
 prior=read(P/'drafts/015-preflight.json')
 assert p['experiments']==prior['experiments'] and p['gameShots']==prior['gameShots']
 assert [r['id'] for r,z in zip(p['lines'],prior['lines'],strict=True) if r!=z]==bridge['revision']['ids']==[10,13,22,24,26]
 assert all((r['id'],r['shot'])==(z['id'],z['shot']) for r,z in zip(p['lines'],prior['lines'],strict=True))
 assert cfg==dict(tr['config'],plan=cfg['plan'])
 assert all(sha(editor/k)==h for k,h in cfg['files'].items())
 return destination.read_bytes()
def validate_output(folder,inputs,job):
 assert (folder/'done.txt').read_text('utf8').strip()==inputs['pilot']['environment']['version']+' '+str(job['engineFrames'])+' frames'
 seq=(W/job['score']).read_text('utf8').splitlines()
 with (folder/'trace.csv').open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
 assert len(seq)==len(r)==job['engineFrames']==len(list(folder.glob('*.jpg')))
 def at(i):return [v for v in r if v['cue']==str(i)]
 a=at(7)[-1];assert [a['near'],a['mid'],a['far']]==['-4.00000','-1.60000','-0.40000']
 assert all(v['near']==v['far']==v['mid'] for v in at(4)+at(5))
 assert any(float(v['split'])==1 and float(v['yaw'])==56 for v in at(6))
 assert any(abs(float(v['branch'])-float(v['actor']))<.1 for v in at(17))
 assert all(float(v['branch'])<-4 for v in at(18))
 assert float(at(18)[-1]['ground'])==-1.4
 hashes={};last=None;same=0
 for text,row in zip(seq,r,strict=True):
  assert ','.join(list(row.values())[:5])==text
  num=int(row['frame']);name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  same+=int(hashes[name]==last);last=hashes[name]
 store(Q/'015'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=same,visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same)
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'015'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 code=build()
 config=dict(pilot=pilot015.inputs(),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film015-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film015-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-015'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert pilot015.inputs()==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film015.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogForest015.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG015_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
