"""Run the original 017 doll material study in an isolated native UE project copy."""
from decisions import *
import subprocess,os,sys
engine=inventory()['Unreal']
E=Path(engine['editor']).parents[2]
def inputs():
 src=R/engine['project'];spec=read(P/'trials/017-doll.json');checks=read(P/'trials/017-materials.json')
 assert engine['installed'] and engine['version']==spec['engine']=='5.8'
 assert sha(P/'drafts/017-framing.json')==spec['plan']==checks['plan']
 assert sha(Path(spec['geometry']))==spec['sha256']==checks['geometry'] and sha(P/'doll017.py')==spec['source']
 base=read(src);assert base['EngineAssociation']=='5.8'
 for mesh,h in read(Path(spec['geometry']))['meshes'].items():
  assert sha(E/'Content'/(mesh.removeprefix('/Engine/')+'.uasset'))==h
 for c in checks['checks'].values():assert sha(P/c['node'])==c['source']
 props={k+'.uasset':sha(src.parent/'Content/LevelPrototyping'/(k+'.uasset')) for k in ['Meshes/SM_Cube','Materials/MI_PrototypeGrid_Gray','Materials/M_PrototypeGrid','Materials/MF_ProcGrid','Textures/T_GridChecker_A']}
 return dict(engine=engine,props=props,base=sha(src),geometry=spec['geometry'],geometrySha=spec['sha256'],plan=spec['plan'],checks=checks['checks'],source=sha(P/'native017.py'),edges=sha(P/'edges017.hlsl.txt'),paint=sha(P/'paint017.hlsl.txt'),driver=sha(Path(__file__)),cfg=sha(P/'studio017.ini'),capture='SceneCapture2D 1080x1080 RGBA8',MRQ=False)
def run():
 assert Path(os.environ['TEMP']).resolve().is_relative_to(D.resolve())
 cfg=inputs();key=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()[:16]
 path=W/('ue017-'+key)
 if path.exists():
  print(path, 'existing run. Read artifacts before revising.');return
 g=guard();ticket=g.SingleWorker(W/'pilot017-worker.json');ticket.acquire()
 try:
  with reserve('unreal-pilot-017'):
   assert cfg==inputs() and not path.exists() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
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
   (W/'pilot017.id').write_bytes(key.encode())
   env=dict(os.environ);env.update({'UE-LocalDataCachePath':str(cache),'UE-SharedDataCachePath':'None','UE-CloudDataCachePath':'None','UE-ZenDataPath':str(cache/'Zen'),'UE-LocalDataCachePathOverride':str(cache),'LOCALAPPDATA':str(path/'User'),'APPDATA':str(path/'User'),'TMP':str(path/'tmp'),'TEMP':str(path/'tmp'),'TMPDIR':str(path/'tmp'),'PYTHONDONTWRITEBYTECODE':'1','STUDIO017':str(path)})
   for name in ['PYTHONPATH','PYTHONHOME','VIRTUAL_ENV']:env.pop(name,None)
   args=[engine['editor'],str(file),'-ExecutePythonScript='+str(path/'native017.py'),'-unattended','-NoSplash','-NoSound','-NoP4','-NoCrashDialog','-NoAnalytics','-NoLiveCoding','-NoShaderWorkerDistributed','-NoZenAutoLaunch','-ddc=InstalledNoZenLocalFallback','-LocalDataCachePath='+str(cache),'-SharedDataCachePath=None','-RenderOffscreen','-NoEditorDomain','-NoAssetRegistryCache','-UserDir='+str(path/'User'),'-abslog='+str(path/'studio.log'),'-NoLogTimes','-stdout','-FullStdOutLogOutput']
   print(path,flush=True)
   with (path/'progress.log').open('xb') as out:
    proc=subprocess.Popen(args,env=env,cwd=path,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    try:ticket.update(child=g.identity(proc.pid))
    finally:rc=proc.wait()
   print('exit',rc, 'frames',len(list((path/'frames').glob('*.png'))))
   assert rc==0 and (path/'done.json').exists()
 finally:ticket.close()
if __name__=='__main__':run()
