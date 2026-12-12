"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue020 import *
import pilot020,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogHarbor020.cs'
def build():
 tr=read(P/'trials/020.json');p=read(planpath(20));bridge=read(Q/'020/pilot.json')
 assert tr['config']['plan']==p['priorPlanSha']==bridge['originalPilotPlan']==sha(P/'drafts/020-bounded.json')
 assert tr['pilotSha']==sha(Q/'020/pilot.json') and bridge['planSha']==sha(planpath(20))
 assert sha(Q/'020'/tr['proof'])==tr['sha256']=='4d1719f65f02473a3183702921ff56bb6ba6f0baa00ad31daf3d3fff08ff728f'
 assert read(Q/'020'/tr['proof'])['inputs']==tr['config']
 assert [(l['id'],l['shot'])for l in p['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/020-bounded.json')['lines']]
 cfg=pilot020.inputs()
 assert cfg==tr['config']
 assert all(sha(editor/k)==h for k,h in cfg['files'].items())
 return destination.read_bytes()
def validate_output(folder,inputs,job):
 assert (folder/'done.txt').read_text('utf-8-sig').strip()==inputs['pilot']['environment']['version']+' '+str(job['engineFrames'])+' frames'
 seq=(W/job['score']).read_text('utf8').splitlines()
 r=[json.loads(x)for x in (folder/'trace.txt').read_text('utf-8-sig').splitlines()]
 assert len(seq)==len(r)==job['engineFrames']==len(list(folder.glob('*.jpg')))
 def at(i):return [v for v in r if v['cue']==i]
 assert all(v['stage']==int(job['cues'][v['cue']-1]['shot'][1:])for v in r)
 report=read(Q/'020'/read(P/'trials/020.json')['proof'])
 assert (folder/'mesh.txt').read_text('utf-8-sig').splitlines()==report['mesh']
 assert pilot020.measure(folder)==report['checks']
 for i in (6,7,8):
  for v in at(i):
   assert all(abs(v['pointA'][k]-v['firstHit'][k])<1e-5 for k in 'xy')
   assert v['firstHit']['z']<v['pointA']['z'] and v['pointB']['x']>.65
 assert set(v['values']['x']for v in at(13))=={0,1}
 assert {v['values']['x']for v in at(18)}=={0} and {v['values']['x']for v in at(19)}=={1}
 for i in [27,28]:
  vals=at(i);assert vals[0]['boat']['x']-vals[-1]['boat']['x']>.07 and vals[0]['values']['z']==0
 assert at(28)[-1]['values']['z']==1
 assert abs(at(33)[-1]['blend']['x']-.5)<1e-6 and at(34)[-1]['blend']['y']==1
 assert len({tuple(v['blend'].values()) for v in at(30)})==4
 from PIL import ImageDraw
 hashes={};last=None;same=0;pairs=[];runs={};static=0
 for num,(text,row) in enumerate(zip(seq,r,strict=True)):
  st=json.loads(text)
  assert row['frame']==num==st['frame'] and row['cue']==st['cue'] and abs(row['phase']-st['t'])<1e-6
  assert abs(sum(row['blend'].values())-1)<1e-5 and min(row['blend'].values())>=0
  name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  equal=hashes[name]==last;same+=int(equal);last=hashes[name]
  static=static+1 if equal else 0
  runs[row['cue']]=max(static,runs.get(row['cue'],0))
 for i in [3,4,5,6,9,10,11,12,13,16,17,18,19,23,25,26,27,28,29,30,33,34,35,36]:
  lane=at(i)
  assert len(lane)==job['cues'][i-1]['count']
  pairs.append([lane[0],lane[-1]])
 assert len(pairs)==24
 sheet=Image.new('RGB',(246*4,269*((len(pairs)+1)//2)),0);draw=ImageDraw.Draw(sheet)
 for j,pair in enumerate(pairs):
  for k,v in enumerate(pair):
   num=int(v['frame']);x=(j%2*2+k)*246;y=j//2*269
   with Image.open(folder/f'{num:06}.jpg') as im:sheet.paste(im.resize((244,244),Image.Resampling.LANCZOS),(x,y))
   draw.text((x+8,y+246),str(v['cue'])+'    '+str(num))
 sheetpath=Q/'020'/(folder.name+'.jpg');sheet.save(sheetpath,quality=97)
 store(Q/'020'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.txt'),hashes=hashes,neighborDuplicates=same,longestByCue=runs,depth=report["checks"],changes=[[a['frame'],b['frame']] for a,b in pairs],sheetSha=sha(sheetpath),visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same,len(pairs))
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'020'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 code=build()
 config=dict(pilot=dict(pilot020.inputs(),plan=job['plan']),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film020-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film020-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-020'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert dict(pilot020.inputs(),plan=job['plan'])==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   with folder.with_suffix('.paths').open('xb')as f:f.write(('\n'.join(config['pilot']['names'])+'\n').encode())
   (W/'film020.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogHarbor020.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG020_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
