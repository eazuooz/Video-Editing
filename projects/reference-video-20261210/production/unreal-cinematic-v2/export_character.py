"""Export real LOD0 geometry and skin influences; never invent teaching data."""
from pathlib import Path
import json, traceback, unreal as u
W=Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2')
try:
    mesh=u.load_asset('/Game/MC_Sample/Demo/Characters/MCUE5v2/Meshes/SKM_MCUE5v2')
    dm=u.DynamicMesh()
    opts=u.GeometryScriptCopyMeshFromAssetOptions();lod=u.GeometryScriptMeshReadLOD()
    result=u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(mesh,dm,opts,lod)
    q=u.GeometryScript_MeshQueries
    positions=[];weights=[]
    for i in range(q.get_num_vertex_i_ds(dm)):
        p,valid=q.get_vertex_position(dm,i)
        positions.append([p.x,p.y,p.z] if valid else None)
        _,row,ok=u.GeometryScript_BoneWeights.get_vertex_bone_weights(dm,i)
        weights.append([[b.bone_index,b.weight] for b in row] if ok else [])
    tris=[];uv=[]
    for i in range(q.get_num_triangle_i_ds(dm)):
        t,valid=q.get_triangle_indices(dm,i)
        if not valid:continue
        a,b,c,uvok=q.get_triangle_u_vs(dm,0,i)
        tris.append([t.x,t.y,t.z]);uv.append([[v.x,v.y] for v in (a,b,c)] if uvok else None)
    _,bones=u.GeometryScript_BoneWeights.get_all_bones_info(dm)
    bone_rows=[]
    for b in bones:
        row={}
        for k in ['name','parent_index','local_transform','world_transform']:
            if hasattr(b,k):row[k]=str(getattr(b,k))
        bone_rows.append(row)
    (W/'character-data.json').write_text(json.dumps({'mesh':mesh.get_path_name(),'lod':0,'positions':positions,'triangles':tris,'triangleUV0':uv,'weights':weights,'bones':bone_rows,'engineVersion':u.SystemLibrary.get_engine_version()}),encoding='utf8')
    docs={n:getattr(u,n).__doc__ for n in ['GeometryScriptBoneInfo','GeometryScriptBoneWeight','GeometryScript_MeshVertexColors','DynamicMeshActor','GeometryScript_Primitives'] if hasattr(u,n)}
    docs['copy']=u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh.__doc__
    docs['create']=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh.__doc__
    docs['classes']=[n for n in dir(u) if n.startswith('GeometryScript') and any(s in n for s in ['Color','Deform','Transform','UV'])]
    (W/'character-api.json').write_text(json.dumps(docs,indent=2),encoding='utf8')
    u.log('CHARACTER_DATA_READY '+str(len(positions)))
except Exception:
    (W/'character-export-error.txt').write_text(traceback.format_exc(),encoding='utf8');raise
