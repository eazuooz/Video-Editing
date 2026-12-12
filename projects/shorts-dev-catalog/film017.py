"""Capture every spoken demonstration pose using the same isolated Unreal renderer as the pilot."""
from cue017 import *
from lock017 import studio
from PIL import Image,ImageDraw
from pilot017 import engine
import numpy as np
def validate():
 source=read(P/'trials/017.json');proof=Q/'017'/source['proof']
 assert sha(proof)==source['sha256'] and sha(Q/'017/pilot.json')==source['pilotSha']
 ev=read(proof)
 assert pilot017.inputs()==source['config']==ev['inputs']
 assert all(sha(studio/f)==h for f,h in ev['assets'].items())
 assert all(sha(Path(ev['capture'])/f)==h for f,h in ev['frames'].items())
 path,data=make()
 assert sha(W/data['score'])==data['scoreSha']
 audit=Q/'017'/('blind-'+data['voice'][:20])/'audit.json'
 assert read(audit)['voice']==data['voice'] and all(sha(audit.parent/f)==h for f,h in read(audit)['files'].items())
 return dict(pilot=ev['inputs'],trial=sha(proof),source=sha(P/'native017.py'),driver=sha(Path(__file__)),timing=sha(path),plan=data['plan'],score=data['scoreSha'],blind=sha(audit)),data
def native_source():
 # Keep the material code, pose function and capture path identical. Replace pilot instants
 # by the locked score; use the persisted D1–D5 studies rather than saving duplicates.
 text=(P/'native017.py').read_text('utf8')
 setup=text[:text.index(' for j,(cue,t) in enumerate(')]
 loop=""" for j,cue,frame,sec,t in read('score.json'):
  trace=pose(cue,t,sec)
  cam.capture_scene()
  u.RenderingLibrary.export_render_target(world,rt,str(P/'frames'),f'{j:06}.png')
  log(json.dumps([j,cue,t,trace]))
"""
 source=setup+loop+text[text.index(" (P/'done.json').write_text"):]
 assert source[source.index('def pose('):]==text[text.index('def pose('):]
 compile(source,'main017.py','exec')
 return source.encode()
def review(path,identity,job,report):
 assert read(path/'inputs.json')==identity['pilot']
 assert read(path/'done.json')['count']==job['engineFrames']
 assert sha(path/'score.json')==job['scoreSha'] and (path/'main017.py').read_bytes()==native_source()
 assert not any(': Error:' in x or 'Failed to compile' in x for x in (path/'progress.log').read_text('utf8','ignore').splitlines())
 trace=[json.loads(s)for s in (path/'trace.txt').read_text('utf8').splitlines()if s.startswith('[')]
 seq=read(path/'score.json');assert len(seq)==len(trace)==len(list((path/'frames').glob('*.png')))
 assert all((x[0],x[1],x[2])==(y[0],y[1],y[4]) for x,y in zip(trace,seq,strict=True))
 for cue in [4,6,11,16,17,20,22,23,25,26]:
  marks=[x[-1]for x in trace if x[1]==cue]
  assert marks
  if cue==6:assert min(m['sun'] for m in marks)<-31<max(m['sun'] for m in marks)
  if cue==16:assert (marks[0]['x'],marks[-1]['x'])==(184,368)
  if cue==17:assert marks[0]['outline']==0 and marks[-1]['outline']==1
  if cue==22:assert all(m['hit']for m in marks) and {m['shaded'] for m in marks}=={0,1}
 samples={};hashes={};n=0;prev=None;longest=0;moves={}
 image=Image.new('RGB',(6*206,math.ceil(23*3/6)*230),'#101d32');draw=ImageDraw.Draw(image)
 for cue in job['cues']:
  if 'nativeStart' not in cue:continue
  count=cue['count'];start=cue['nativeStart'];changes=0;last=None;still=0
  for j in range(count):
   index=start+j;fname=f'{index:06}.png';pic=path/'frames'/fname;hashes[fname]=sha(pic)
   assert pic.stat().st_size>40000
   if j%12==0 or j in [4,count//2,count-5]:
    with Image.open(pic) as im:
     assert im.size==(1080,1080)
     sample=im.convert('RGB').resize((206,206),Image.Resampling.LANCZOS)
    rgb=np.asarray(sample,dtype=np.int16)
    assert rgb.std()>19 and rgb[22,7].sum()>105,(fname,rgb.std())
    if last is not None:
     if np.any(np.abs(rgb-last)>16):changes+=1;still=0
     else:still+=1;longest=max(still,longest)
    last=rgb
    if j in [4,count//2,count-5]:
     x=n%6*206;y=n//6*230
     image.paste(sample,(x,y));draw.text((x+8,y+207),f"{cue['id']}    {index}");n+=1
     samples[fname]=cue['id']
  moves[cue['id']]=changes
  assert changes>1,(cue['id'],changes)
 assert len(hashes)==job['engineFrames'] and n==69
 sheet=report.with_suffix('.jpg');image.save(sheet,quality=95)
 store(report,dict(inputs=identity,folder=(path/'frames').as_posix(),hashes=hashes,samples=samples,moves=moves,longestStaticSampleRun=longest,sheetSha=sha(sheet),trace=sha(path/'trace.txt'),main=sha(path/'main017.py'),approved=False))
 print('Verified frames',len(hashes),sheet,sha(report))
def run():
 assert Path(os.environ['TEMP']).resolve().is_relative_to(D.resolve())
 identity,job=validate();key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()[:16]
 path=W/('film017-'+key);report=Q/'017'/(path.name+'.json');cfg=identity['pilot']
 if report.exists():
  r=read(report);assert r['inputs']==identity and all(sha(Path(r['folder'])/f)==h for f,h in r['hashes'].items());print('Verified existing film',report);return
 g=guard();ticket=g.SingleWorker(W/'film017-worker.json');ticket.acquire()
 try:
  with reserve('unreal-film-017'):
   assert validate()[0]==identity and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
   if path.exists():
    assert (path/'done.json').exists(),'Partial run preserved. Inspect before any change.'
    review(path,identity,job,report);return
   assert shutil.disk_usage(D).free>max(job['engineFrames']*5*1024**2,35*2**30)
   src=R/engine['project'];project=read(src)
   project['Plugins'] += [dict(Name=n,Enabled=True) for n in ('PythonScriptPlugin','EditorScriptingUtilities','MovieRenderPipeline') if n not in [r['Name'] for r in project['Plugins']]]
   path.mkdir();store(path/'inputs.json',cfg);file=path/src.name;store(file,project)
   for n in ('Config','Content','User','frames','tmp'):(path/n).mkdir()
   for k,h in cfg['props'].items():
    dst=path/'Content/LevelPrototyping'/k;dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src.parent/'Content/LevelPrototyping'/k,dst);assert sha(dst)==h
   cache=D/'cache/Unreal58';cache.mkdir(exist_ok=True,parents=True)
   shutil.copyfile(P/'studio017.ini',path/'Config/DefaultEngine.ini')
   for k in ('native017.py','paint017.hlsl.txt','edges017.hlsl.txt',*(i['node'] for i in cfg['checks'].values())):shutil.copyfile(P/k,path/k)
   shutil.copyfile(cfg['geometry'],path/'doll.json')
   shutil.copyfile(W/job['score'],path/'score.json')
   (path/'main017.py').write_bytes(native_source())
   store(path/'film.json',identity)
   (W/'film017.id').write_bytes(key.encode())
   env=dict(os.environ);env.update({'UE-LocalDataCachePath':str(cache),'UE-SharedDataCachePath':'None','UE-CloudDataCachePath':'None','UE-ZenDataPath':str(cache/'Zen'),'UE-LocalDataCachePathOverride':str(cache),'LOCALAPPDATA':str(path/'User'),'APPDATA':str(path/'User'),'TMP':str(path/'tmp'),'TEMP':str(path/'tmp'),'TMPDIR':str(path/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','STUDIO017':str(path)})
   for name in ['PYTHONPATH','PYTHONHOME','VIRTUAL_ENV']:env.pop(name,None)
   args=[engine['editor'],str(file),'-ExecutePythonScript='+str(path/'main017.py'),'-unattended','-NoSplash','-NoSound','-NoP4','-NoCrashDialog','-NoAnalytics','-NoLiveCoding','-NoShaderWorkerDistributed','-NoZenAutoLaunch','-ddc=InstalledNoZenLocalFallback','-LocalDataCachePath='+str(cache),'-SharedDataCachePath=None','-RenderOffscreen','-NoEditorDomain','-NoAssetRegistryCache','-UserDir='+str(path/'User'),'-abslog='+str(path/'studio.log'),'-NoLogTimes','-stdout','-FullStdOutLogOutput']
   print(path,flush=True)
   with (path/'progress.log').open('xb') as out:
    proc=subprocess.Popen(args,env=env,cwd=path,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    try:ticket.update(child=g.identity(proc.pid))
    finally:rc=proc.wait()
   print('exit',rc, 'frames',len(list((path/'frames').glob('*.png'))))
   assert rc==0 and (path/'done.json').exists()
   review(path,identity,job,report)
 finally:ticket.close()
if __name__=='__main__':run()
