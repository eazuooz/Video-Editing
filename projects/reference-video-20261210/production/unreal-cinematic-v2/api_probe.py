from pathlib import Path
import json, unreal as u
W=Path('D:/YamyamProduction/reference-video-20261210/unreal-cinematic-v2')
queries={
 'GeometryScript_NewAssetUtils':['create_new_static_mesh_asset_from_mesh'],
 'GeometryScript_VertexColors':['set_mesh_per_vertex_colors'],
 'GeometryScript_List':['convert_array_to_color_list'],
 'GeometryScript_AssetUtils':['copy_mesh_to_static_mesh'],
 'GeometryScript_MeshQueries':['get_triangle_normals'],
 'MovieScenePrimitiveMaterialTrack':['set_material_index'],
 'MovieSceneParameterSection':['add_scalar_parameter_key'],
 'GeometryScriptCreateNewStaticMeshAssetOptions':[],
 'GeometryScriptCopyMeshToAssetOptions':[],
 'MoviePipelineDeferredPassBase':[],
 'SceneTextureId':[],
 'MaterialExpressionSceneDepth':[],
 'GeometryScript_SkeletalMesh':['get_bone_pose_for_time'],
}
out={}
for n,methods in queries.items():
 c=getattr(u,n,None)
 if c:out[n]={'doc':c.__doc__,'methods':{m:getattr(c,m).__doc__ for m in methods if hasattr(c,m)}}
out['skeletalClasses']=[n for n in dir(u) if any(s in n for s in ['AnimPose','SkeletalMesh']) and 'Factory' not in n]
(W/'api-probe.json').write_text(json.dumps(out,indent=2),encoding='utf8')
