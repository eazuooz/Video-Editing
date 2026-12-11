from pathlib import Path
import json, unreal as u
out={}
for name in ['AnimPoseExtensions','AnimPoseEvaluationOptions','AnimPoseSpaces','AnimationBlueprintLibrary','GeometryScript_MeshSimplification','GeometryScriptSimplifyMeshOptions','GeometryScript_Primitives']:
 obj=getattr(u,name,None)
 out[name]={'doc':getattr(obj,'__doc__',''),'methods':{k:getattr(getattr(obj,k),'__doc__','') for k in dir(obj) if not k.startswith('_') and any(t in k for t in ['pose','bone','time','simplif','rectangle'])}} if obj else None
Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2/api-animation.json').write_text(json.dumps(out,indent=2),encoding='utf8')
