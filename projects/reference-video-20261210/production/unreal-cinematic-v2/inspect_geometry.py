from pathlib import Path
import json, unreal as u
W=Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2')
names=[x for x in dir(u) if x.startswith('GeometryScript') and any(k in x.lower() for k in ['quer','bone','uv','read','list','skeletal'])]
out={}
for name in names:
 obj=getattr(u,name)
 out[name]={key:getattr(getattr(obj,key),'__doc__','') for key in dir(obj) if not key.startswith('_') and any(x in key for x in ['vertex','triangle','bone','uv','position','array','skin','color'])}
 if not out[name]:out[name]=getattr(obj,'__doc__','')
out['mesh']=[]
reg=u.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_path('/Game/MC_Sample/Demo/Characters',True):
 if str(a.asset_class_path.asset_name)=='SkeletalMesh':out['mesh'].append(str(a.package_name))
(W/'geometry-api.json').write_text(json.dumps(out,indent=2),encoding='utf8')
