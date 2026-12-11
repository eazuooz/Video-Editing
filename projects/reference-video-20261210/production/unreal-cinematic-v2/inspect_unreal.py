"""Read installed engine API and chosen sample assets without editing them."""
from pathlib import Path
import json, unreal as u
W=Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2')
out={}
for name in ['GeometryScript_AssetUtils','GeometryScript_MeshQueryFunctions','GeometryScript_MeshReadWriteUVFunctions','GeometryScript_MeshVertexColorFunctions','GeometryScript_MeshBoneWeightFunctions','GeometryScript_SceneUtils','GeometryScript_MeshSamplingFunctions','GeometryScriptCopyMeshFromAssetOptions','GeometryScriptMeshReadLOD','GeometryScriptCopyMeshFromComponentOptions']:
    obj=getattr(u,name,None)
    out[name]={'doc':getattr(obj,'__doc__',''),'methods':{key:getattr(getattr(obj,key),'__doc__','') for key in dir(obj) if not key.startswith('_') and any(x in key for x in ['vertex','triangle','skeletal','skin','bone','uv','component'])}} if obj else None
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
out['meshes']=[];out['clips']=[]
for a in registry.get_assets_by_path('/Game/Characters',True):
    if str(a.asset_class_path.asset_name)=='SkeletalMesh':
        obj=a.get_asset();out['meshes'].append({'path':obj.get_path_name(),'skeleton':obj.get_editor_property('skeleton').get_path_name()})
for root in ['/Game/Characters','/Game/FreeSampleAnimationSet','/Game/FreeAnimationSet','/Game/MC_Sample']:
    for a in registry.get_assets_by_path(root,True):
        if str(a.asset_class_path.asset_name)=='AnimSequence' and any(s in str(a.asset_name).lower() for s in ['idle','wave','walk','drink','stretch','look','reach']):
            out['clips'].append({'path':str(a.package_name),'skeleton':str(a.get_tag_value('Skeleton')),'length':str(a.get_tag_value('SequenceLength'))})
(W/'engine-inventory.json').write_text(json.dumps(out,indent=2),encoding='utf8')
u.log('SHADER_INVENTORY_COMPLETE')
