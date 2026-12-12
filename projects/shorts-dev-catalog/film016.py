"""Bind each Unity frame to locked speech, preserving the exact visual experiment from the pilot."""
from cue016 import *
import pilot016,csv
from PIL import Image
editor=R/unity/'Assets/Editor'
destination=editor/'CatalogCourier016.cs'
def build():
 tr=read(P/'trials/016.json');p=read(planpath(16));bridge=read(Q/'016/pilot.json')
 assert tr['config']['plan']==p['priorPlanSha']==bridge['originalPilotPlan']==sha(P/'drafts/016-preflight.json')
 assert tr['pilotSha']==sha(Q/'016/pilot.json') and bridge['planSha']==sha(planpath(16))
 assert sha(Q/'016'/tr['proof'])==tr['sha256']=='f84a0117f1233ba93bd037a8af4f375a4e32232b476c60c35822b222780e1cb3'
 assert read(Q/'016'/tr['proof'])['inputs']==tr['config']
 assert [(l['id'],l['shot'])for l in p['lines']]==[(l['id'],l['shot']) for l in read(P/'drafts/016-preflight.json')['lines']]
 assert read(P/'fixtures/016-poses.json')==dict(read(P/'drafts/016-poses-preflight.json'),plan=sha(planpath(16)))
 cfg=pilot016.inputs()
 assert cfg==dict(tr['config'],plan=cfg['plan'])
 assert all(sha(editor/k)==h for k,h in cfg['files'].items())
 return destination.read_bytes()
def validate_output(folder,inputs,job):
 assert (folder/'done.txt').read_text('utf8').strip()==inputs['pilot']['environment']['version']+' '+str(job['engineFrames'])+' frames'
 seq=(W/job['score']).read_text('utf8').splitlines()
 with (folder/'trace.csv').open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
 assert len(seq)==len(r)==job['engineFrames']==len(list(folder.glob('*.jpg')))
 def at(i):return [v for v in r if v['cue']==str(i)]
 assert [int(at(7)[i]['choices']) for i in [0,-1]]==[1,600]
 assert float(at(4)[-1]['turnL'])==108
 assert all(float(v['crownL'])==0 and float(v['crownR'])==.52 and v['capL']==v['capR']=='0' for v in at(21))
 assert all((v['capL']==v['capR']=='1' and float(v['crownL'])==0 and float(v['crownR'])==.52) or
   (v['capL']==v['capR']=='0' and float(v['crownL'])==float(v['crownR'])==1) for v in at(22)+at(23))
 assert (folder/'mesh.txt').read_text('utf8').splitlines()==['EAThe80_Prop_Cap_01a_LOD0','600','894','-1']
 from PIL import ImageDraw
 hashes={};last=None;same=0;pairs=[]
 for text,row in zip(seq,r,strict=True):
  assert ','.join(row.values())==text
  num=int(row['frame']);name=f'{num:06}.jpg';im=folder/name
  with Image.open(im) as pic:pic.load();assert pic.size==(1080,1080)
  hashes[name]=sha(im)
  same+=int(hashes[name]==last);last=hashes[name]
 for i in pilot016.cues:
  segment=at(i)
  for a,b in zip(segment,segment[1:]):
   if any(a[z]!=b[z] for z in ('capL','capR','sidesL','fringeL')):pairs.append([a,b])
 assert len(pairs)>=10
 sheet=Image.new('RGB',(246*4,269*((len(pairs)+1)//2)),0);draw=ImageDraw.Draw(sheet)
 for j,pair in enumerate(pairs):
  for k,v in enumerate(pair):
   num=int(v['frame']);x=(j%2*2+k)*246;y=j//2*269
   with Image.open(folder/f'{num:06}.jpg') as im:sheet.paste(im.resize((244,244),Image.Resampling.LANCZOS),(x,y))
   draw.text((x+8,y+246),v['cue']+'    '+str(num))
 sheetpath=Q/'016'/(folder.name+'.jpg');sheet.save(sheetpath,quality=97)
 store(Q/'016'/(folder.name+'.json'),dict(inputs=inputs,folder=folder.as_posix(),trace=sha(folder/'trace.csv'),hashes=hashes,neighborDuplicates=same,changes=[[a['frame'],b['frame']] for a,b in pairs],sheetSha=sha(sheetpath),visualReview=False,final=False))
 print('Verified engine footage',folder.name,len(r),same,len(pairs))
def main():
 disk();p,job=make()
 assert not job['shortages'],job['shortages']
 audit=Q/'016'/('blind-'+job['voice'][:20])/'audit.json'
 assert read(audit)['voice']==job['voice'] and read(audit)['plan']==job['plan']
 code=build()
 config=dict(pilot=pilot016.inputs(),score=job['scoreSha'],timing=sha(p),source=hashlib.sha256(code).hexdigest(),voiceReview=sha(audit))
 key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:16]
 folder=W/('film016-'+key);log=folder.with_suffix('.log')
 if (folder/'done.txt').is_file():return validate_output(folder,config,job)
 assert not folder.exists() and not log.exists(),'Inspect existing partial capture first'
 g=guard();ticket=g.SingleWorker(W/'film016-worker.json');ticket.acquire()
 try:
  with reserve('unity-film-016'):
   assert not (R/unity/'Temp/UnityLockfile').exists() and not folder.exists() and not log.exists()
   assert pilot016.inputs()==config['pilot'] and sha(p)==config['timing'] and sha(W/job['score'])==job['scoreSha']
   assert sha(destination)==config['source']
   scorepath=folder.with_suffix('.csv')
   if not scorepath.exists():scorepath.write_bytes((W/job['score']).read_bytes())
   assert sha(scorepath)==job['scoreSha']
   cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1']))['unityGiCache']
   assert Path(cache).resolve().is_relative_to(D.resolve())
   store(folder.with_suffix('.inputs.json'),config)
   (W/'film016.id').write_bytes(key.encode())
   proc=subprocess.Popen([config['pilot']['environment']['editor'],'-batchmode','-quit','-projectPath',str(R/unity),'-executeMethod','CatalogCourier016.Run','-giCustomCacheLocation',cache,'-logFile',str(log)],env=dict(os.environ,CATALOG016_FILM="1"),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
   try:ticket.update(child=g.identity(proc.pid))
   finally:rc=proc.wait()
   assert rc==0,(rc,log)
   assert sha(destination)==config['source'] and sha(scorepath)==job['scoreSha']
   validate_output(folder,config,job)
 finally:ticket.close()
if __name__=='__main__':main()
