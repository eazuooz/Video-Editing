"""Copy the two already licensed imported packs into a dedicated shader test project."""
from pathlib import Path
import json, shutil

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path('D:/Github/VideoEditing/unity/VideoEditing')
DEST=Path('D:/YamyamProduction/reference-video-20261210/analysis-v1/LocalUnity')
assert str(DEST.resolve()).lower().startswith('d:\\yamyamproduction\\reference-video-20261210\\')
for folder in ['Assets/ShaderJourney/Editor','Assets/Settings','ProjectSettings','Packages']:
    (DEST/folder).mkdir(parents=True,exist_ok=True)
packs=['020-old-town-environment-town-and-courtyards-godot-unity-blend','047-philipp-stylized-modular-low-poly-character']
for pack in packs:
    rel=Path('Assets/ThirdParty/YamyamAssetLibrary')/pack
    shutil.copytree(SOURCE/rel,DEST/rel,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.cs','*.cs.meta'))
    shutil.copy2(str(SOURCE/rel)+'.meta',str(DEST/rel)+'.meta')
for p in (SOURCE/'Assets/Settings').iterdir():
    if p.is_file():shutil.copy2(p,DEST/'Assets/Settings'/p.name)
for filename in ['ProjectVersion.txt','GraphicsSettings.asset','QualitySettings.asset','ProjectSettings.asset']:
    shutil.copy2(SOURCE/'ProjectSettings'/filename,DEST/'ProjectSettings'/filename)
deps={'com.unity.render-pipelines.universal':'17.6.0'}
for module in ['animation','audio','director','imageconversion','imgui','jsonserialize','particlesystem','physics','ui','uielements','umbra','unitywebrequest','unitywebrequesttexture','video']:
    deps['com.unity.modules.'+module]='1.0.0'
(DEST/'Packages/manifest.json').write_text(json.dumps({'dependencies':deps},indent=2),encoding='utf-8')
for p in (ROOT/'production/unity-staging').iterdir():
    target=DEST/'Assets/ShaderJourney'/('Editor' if p.name.endswith(('Builder.cs','Capture.cs')) else '')/p.name
    shutil.copy2(p,target)
print(json.dumps({'project':str(DEST),'packsCopied':packs,'existingProjectModified':False},ensure_ascii=False))
