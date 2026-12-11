"""Isolated UE 5.8 shader-film revision; shared vendor content stays read-only."""
from pathlib import Path
import json, subprocess, urllib.request, hashlib, os

ROOT = Path('D:/Github/VideoEditing')
HERE = Path(__file__).resolve().parent
WORK = Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2')
UE = Path('C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe')
PROJECT = WORK/'Unreal/ShaderJourney.uproject'

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')

def setup():
    for sub in ('temp','audio','captures','delivery','logs','textures','Unreal/Config','Unreal/Content'):
        (WORK/sub).mkdir(parents=True, exist_ok=True)
    template = ROOT/'projects/animation-assigning/production/local/unreal-kit-v2/unreal-worker/A01Worker.uproject'
    descriptor=json.loads(template.read_text('utf8'))
    descriptor['Description']='YamyamCoding Shader Journey cinematic revision, owned scenes only'
    descriptor['Plugins'].append({'Name':'GeometryScripting','Enabled':True})
    save(PROJECT,descriptor)
    config='''[/Script/Engine.RendererSettings]
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.GenerateMeshDistanceFields=True
r.RayTracing=False
r.Shadow.Virtual.Enable=1
r.SkinCache.CompileShaders=True
r.DefaultFeature.AutoExposure=False
r.DefaultFeature.MotionBlur=False

[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Engine/Maps/Templates/Template_Default
GameDefaultMap=/Engine/Maps/Templates/Template_Default

[/Script/PythonScriptPlugin.PythonScriptPluginSettings]
bRemoteExecution=False
'''
    (WORK/'Unreal/Config/DefaultEngine.ini').write_text(config,encoding='utf8')
    for name in ('Characters','FreeAnimationLibrary','FreeSampleAnimationSet','FreeAnimationsPack','FreeAnimationsPack2','FreeAnimationSet','MC_Sample'):
        src=ROOT/'GameAnimationSample/Content'/name;dst=WORK/'Unreal/Content'/name
        if not dst.exists():
            quoted=lambda p:"'"+str(p).replace("'","''")+"'"
            subprocess.run(['powershell','-NoProfile','-Command','New-Item -ItemType Junction -Path '+quoted(dst)+' -Target '+quoted(src)+' | Out-Null'],check=True)
        assert dst.resolve()==src.resolve()

def command(script, name, null=True):
    args=[str(UE),str(PROJECT),'-run=pythonscript','-script='+str(HERE/script),'-unattended','-nosound','-nosplash','-NoLiveCoding','-abslog='+str(WORK/'logs'/(name+'-engine.log'))]
    if null:args.append('-nullrhi')
    with (WORK/'logs'/(name+'.log')).open('wb') as log:
        env=os.environ.copy();env.update(TEMP=str(WORK/'temp'),TMP=str(WORK/'temp'))
        subprocess.run(args,stdout=log,stderr=log,check=True,env=env,creationflags=subprocess.CREATE_NO_WINDOW)

def textures():
    rows=[]
    for asset in ['brick_wall_001','cobblestone_floor_04']:
        request=urllib.request.Request('https://api.polyhaven.com/files/'+asset,headers={'User-Agent':'YamyamCoding-video-production/1.0'})
        with urllib.request.urlopen(request,timeout=30) as response: data=json.load(response)
        save(WORK/'textures'/(asset+'.json'),data)
        for kind, aliases in [('diff',('diff','Diffuse')),('nor_dx',('nor_dx',)),('rough',('rough','Rough'))]:
            key=next(x for x in aliases if x in data)
            item=data[key]['2k']['png'];url=item['url'];dest=WORK/'textures'/url.rsplit('/',1)[1]
            if not dest.exists():urllib.request.urlretrieve(url,dest)
            rows.append({'asset':asset,'kind':kind,'file':str(dest),'url':url,'license':'CC0','licenseSource':'https://polyhaven.com/license','sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
    save(HERE/'texture-sources.json',rows)

if __name__=='__main__':
    import sys
    setup()
    if len(sys.argv)>1 and sys.argv[1]=='textures':textures()
    else:command('inspect_unreal.py','inspect')
