#if UNITY_EDITOR
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Yamyam.ShaderJourney;

public static class ShaderJourneyBuilder
{
    const string Out="Assets/VideoScenes/ShaderJourney";
    const string Source="Assets/ThirdParty/YamyamAssetLibrary/";
    const string Town=Source+"020-old-town-environment-town-and-courtyards-godot-unity-blend/EmaceArt/19th Century Town and Courtyards/Prefabs/";
    const string Character=Source+"047-philipp-stylized-modular-low-poly-character/EmaceArt/Character#1 PHILIPP/Tourists/";
    public static readonly string[] Modes={"overview","vertices","skinning","weights","mesh","uv","normal","occlusion","depth","effects","water_render","postprocess","interior","order_far","order_near","surface","solid"};
    static void Guard()
    {
        string path=Path.GetFullPath(Application.dataPath).Replace('\\','/');
        if(!path.Equals("D:/YamyamProduction/reference-video-20261210/analysis-v1/LocalUnity/Assets",StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("Run only in the dedicated ShaderJourney LocalUnity project. Shared Unity scenes are protected.");
    }
    [MenuItem("Yamyam/Shader Journey/Build editable stages (isolated only)")]
    public static void BuildAll()
    {
        Guard();Directory.CreateDirectory(Out);AssetDatabase.Refresh();
        foreach(string mode in Modes)Build(mode);AssetDatabase.SaveAssets();
        File.WriteAllText(Path.Combine(Path.GetDirectoryName(Application.dataPath),"shader-journey-build-report.json"),
            "{\"sceneSaved\":true,\"captureComplete\":false,\"qaComplete\":false,\"stages\":"+Modes.Length+"}");
    }
    public static ShaderJourneyStage Build(string mode)
    {
        Guard();if(!Modes.Contains(mode))throw new ArgumentException("Unsupported scene mode: "+mode);
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        string folder=Out+"/"+mode;Directory.CreateDirectory(folder);AssetDatabase.Refresh();
        var stage=new GameObject("ShaderJourney_"+mode).AddComponent<ShaderJourneyStage>();stage.mode=mode;
        RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.13f,.16f,.17f);
        RenderSettings.fog=false;Time.captureFramerate=60;
        var key=new GameObject("Sun_fixed_for_comparison").AddComponent<Light>();key.type=LightType.Directional;key.color=new Color(1,.82f,.6f);key.intensity=1.5f;key.transform.rotation=Quaternion.Euler(31,-32,0);stage.keyLight=key;
        Cube("Ground",new Vector3(0,mode.StartsWith("water")?-1.15f:-.15f,5),new Vector3(18,.3f,24),new Color(.27f,.31f,.29f),folder);
        for(int side=-1;side<=1;side+=2)for(int n=0;n<3;n++){
            var house=Instance(Town+"Bld/EA_BLD_House_02a_PRE.prefab","Town_"+side+"_"+n,new Vector3(side*5.1f,0,4+n*6.5f),Quaternion.Euler(0,side<0?90:-90,0));house.transform.localScale*=.7f;
        }
        Instance(Town+"Nature/EA_Tree_01a_PRE.prefab","Tree_distance_anchor",new Vector3(3.7f,0,10),Quaternion.identity).transform.localScale*=.7f;
        Cube("Lamp_light_source",new Vector3(-1.8f,1.8f,4.3f),new Vector3(.17f,.24f,.17f),new Color(3.5f,2.2f,.5f),folder);
        GameObject actor=Instance(Character+"Prefabs/EA_C_Tourist_idle_03_Bottle_1.prefab","Persistent_actor",new Vector3(0,0,5),Quaternion.Euler(0,180,0));
        NormalizeActor(actor,1.85f);stage.actor=actor;
        var animator=actor.GetComponentInChildren<Animator>();if(animator){animator.applyRootMotion=false;animator.cullingMode=AnimatorCullingMode.AlwaysAnimate;}
        stage.sourceClip=AssetDatabase.LoadAssetAtPath<AnimationClip>(Character+"Animations_Humanoid/Tourist_idle_03_Bottle_1.anim");
        if(!stage.sourceClip)throw new FileNotFoundException("Existing imported animation missing; do not replace with hand-keyed joints.");
        stage.skin=actor.GetComponentsInChildren<SkinnedMeshRenderer>().OrderByDescending(x=>x.sharedMesh?x.sharedMesh.vertexCount:0).FirstOrDefault();
        if(!stage.skin||!stage.skin.sharedMesh)throw new InvalidOperationException("Character needs a valid skinned mesh.");
        stage.selectedVertex=SelectArmVertex(stage.skin);
        stage.selectedBone=Array.FindIndex(stage.skin.bones,b=>b&&(b.name.ToLower().Contains("forearm")||b.name.ToLower().Contains("lowerarm")));
        if(stage.selectedBone<0)stage.selectedBone=stage.skin.sharedMesh.boneWeights[stage.selectedVertex].boneIndex0;
        if(mode=="weights"){
          int part=0;string targetBone=stage.skin.bones[stage.selectedBone].name;
          foreach(var partSkin in actor.GetComponentsInChildren<SkinnedMeshRenderer>()){
            int partBone=Array.FindIndex(partSkin.bones,b=>b&&b.name==targetBone);
            var weighted=UnityEngine.Object.Instantiate(partSkin.sharedMesh);weighted.name="Actual_imported_bone_weights";
            var colors=new Color[weighted.vertexCount];var bw=weighted.boneWeights;
            for(int i=0;i<colors.Length;i++){
                float weight=(bw[i].boneIndex0==partBone?bw[i].weight0:0)+(bw[i].boneIndex1==partBone?bw[i].weight1:0)+(bw[i].boneIndex2==partBone?bw[i].weight2:0)+(bw[i].boneIndex3==partBone?bw[i].weight3:0);
                colors[i]=Color.Lerp(new Color(.045f,.12f,.16f),new Color(1,.36f,.04f),weight);
            }
            weighted.colors=colors;AssetDatabase.CreateAsset(weighted,folder+"/ActualBoneWeights_"+(part++)+".asset");partSkin.sharedMesh=weighted;
          }
        }
        var wallGo=Instance(Town+"Walls/EA_concrete_wall_01a_PRE.prefab","Occluding_wall",new Vector3(0,0,3.5f),Quaternion.identity);
        FitBox(wallGo,new Vector3(4.1f,.85f,.3f));stage.wall=wallGo.GetComponentInChildren<Renderer>();
        if(!stage.wall)throw new InvalidOperationException("Imported wall has no renderer");
        var camera=new GameObject("ShotCamera_FHD60").AddComponent<Camera>();camera.fieldOfView=42;camera.nearClipPlane=.1f;camera.farClipPlane=55;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.08f,.12f,.14f);camera.allowHDR=true;camera.depthTextureMode=DepthTextureMode.Depth;
        camera.transform.position=new Vector3(4.9f,2.6f,-4.7f);camera.transform.LookAt(new Vector3(0,1.1f,5));stage.shotCamera=camera;
        bool actorClose=new[]{"vertices","skinning","weights","mesh","uv","normal","surface","solid"}.Contains(mode);
        if(actorClose){camera.transform.position=new Vector3(3.1f,1.7f,1.1f);camera.transform.LookAt(new Vector3(0,1.02f,5));wallGo.SetActive(false);}
        var originals=UnityEngine.Object.FindObjectsByType<Renderer>();
        var mats=new List<Material>();int index=0;
        foreach(var renderer in originals){
            var replacement=new List<Material>();
            foreach(var original in renderer.sharedMaterials){
                var m=new Material(Shader.Find("Yamyam/ShaderJourney/Surface"));m.name=renderer.name+"_"+index;
                if(original){
                    Texture texture=original.HasProperty("_BaseMap")?original.GetTexture("_BaseMap"):(original.HasProperty("_MainTex")?original.GetTexture("_MainTex"):null);
                    if(texture)m.SetTexture("_BaseMap",texture);
                    if(original.HasProperty("_BaseColor"))m.SetColor("_BaseColor",original.GetColor("_BaseColor"));else if(original.HasProperty("_Color"))m.SetColor("_BaseColor",original.GetColor("_Color"));
                }
                bool actorPart=renderer.transform.IsChildOf(actor.transform);
                if(actorClose&&!actorPart)m.SetColor("_BaseColor",m.GetColor("_BaseColor")*.17f);
                if(mode=="uv"&&actorPart)m.SetFloat("_Mode",2);
                if(mode=="solid"&&actorPart){m.SetFloat("_Mode",1);m.SetColor("_BaseColor",new Color(.45f,.78f,.76f));}
                if(mode=="weights"&&renderer is SkinnedMeshRenderer)m.SetFloat("_Mode",6);
                if(mode=="depth")m.SetFloat("_Mode",4);
                if(mode=="effects"&&actorPart)m.SetFloat("_Mode",5);
                if(mode=="occlusion"&&actorPart){m.SetFloat("_ZTest",(float)CompareFunction.Always);m.renderQueue=2600;}
                AssetDatabase.CreateAsset(m,folder+"/Surface_"+(index++)+".mat");mats.Add(m);replacement.Add(m);
            }
            renderer.sharedMaterials=replacement.ToArray();
        }
        stage.sceneRenderers=originals;stage.surfaceMaterials=mats.ToArray();
        if(mode=="order_far"||mode=="order_near"){
            var ordered=originals.OrderBy(r=>(r.bounds.center-camera.transform.position).sqrMagnitude).ToArray();
            if(mode=="order_far")Array.Reverse(ordered);
            for(int rank=0;rank<ordered.Length;rank++)foreach(var mat in ordered[rank].sharedMaterials)mat.renderQueue=2000+rank;
            File.WriteAllText(Path.Combine(Path.GetDirectoryName(Application.dataPath),mode+"-draw-order.txt"),string.Join("\n",ordered.Select((r,i)=>i+" | "+r.name+" | camera distance "+Vector3.Distance(r.bounds.center,camera.transform.position).ToString("F3"))));
        }
        if(mode=="interior"){
            wallGo.SetActive(false);
            actor.SetActive(false);
            var window=GameObject.CreatePrimitive(PrimitiveType.Quad);window.name="Interior_mapping_actual_flat_quad";window.transform.position=new Vector3(0,1.45f,4);window.transform.localScale=new Vector3(1.8f,1.8f,1);
            var mat=new Material(Shader.Find("Yamyam/ShaderJourney/Interior"));AssetDatabase.CreateAsset(mat,folder+"/Interior.mat");window.GetComponent<Renderer>().sharedMaterial=mat;
        }
        if(mode=="normal"){
            var plate=GameObject.CreatePrimitive(PrimitiveType.Quad);plate.name="Normal_lighting_surface";plate.transform.position=new Vector3(1.05f,1.65f,4.6f);plate.transform.localScale=Vector3.one*.75f;
            var material=new Material(Shader.Find("Yamyam/ShaderJourney/Surface"));material.SetColor("_BaseColor",Color.white);AssetDatabase.CreateAsset(material,folder+"/NormalPlate.mat");plate.GetComponent<Renderer>().sharedMaterial=material;stage.normalPlate=plate.transform;
            var line=new GameObject("Normal_of_rotating_surface").AddComponent<LineRenderer>();line.positionCount=2;line.startWidth=.015f;line.endWidth=.009f;line.sharedMaterial=AssetMaterial(folder,"PlateArrow",new Color(.23f,.83f,.8f));stage.plateNormalLine=line;
        }
        if(mode=="skinning"||mode=="weights"){
            var boneMaterial=new Material(Shader.Find("Yamyam/ShaderJourney/Surface"));boneMaterial.SetFloat("_Mode",1);boneMaterial.SetFloat("_ZTest",(float)CompareFunction.Always);boneMaterial.SetColor("_BaseColor",new Color(.23f,.83f,.8f));boneMaterial.renderQueue=2700;AssetDatabase.CreateAsset(boneMaterial,folder+"/BoneOverlay.mat");
            var parents=new List<Transform>();var children=new List<Transform>();var boneLines=new List<LineRenderer>();
            foreach(var bone in stage.skin.bones){
                if(!bone||!bone.parent||!stage.skin.bones.Contains(bone.parent))continue;
                var line=new GameObject("Actual_bone_"+bone.name).AddComponent<LineRenderer>();line.positionCount=2;line.startWidth=.009f;line.endWidth=.009f;line.sharedMaterial=boneMaterial;
                parents.Add(bone.parent);children.Add(bone);boneLines.Add(line);
            }
            stage.boneParents=parents.ToArray();stage.boneChildren=children.ToArray();stage.boneLines=boneLines.ToArray();
        }
        var marker=GameObject.CreatePrimitive(PrimitiveType.Sphere);marker.name="Selected_actual_vertex";marker.transform.localScale=Vector3.one*.035f;UnityEngine.Object.DestroyImmediate(marker.GetComponent<Collider>());stage.selectionMarker=marker.transform;
        marker.GetComponent<Renderer>().sharedMaterial=AssetMaterial(folder,"Selection",new Color(1,.74f,.2f));marker.SetActive(actorClose);
        var arrow=new GameObject("Actual_normal_direction").AddComponent<LineRenderer>();arrow.positionCount=2;arrow.startWidth=.012f;arrow.endWidth=.006f;arrow.sharedMaterial=AssetMaterial(folder,"Normal",new Color(.35f,.85f,.8f));arrow.gameObject.SetActive(mode=="normal");stage.normalArrow=arrow;
        if(mode=="vertices"){
            Material pointMaterial=AssetMaterial(folder,"Points",new Color(.64f,.92f,.9f));
            var skins=actor.GetComponentsInChildren<SkinnedMeshRenderer>();int total=skins.Sum(s=>s.sharedMesh.vertexCount);int stride=Math.Max(1,total/1600);
            foreach(var source in skins)for(int i=0;i<source.sharedMesh.vertexCount;i+=stride){var point=GameObject.CreatePrimitive(PrimitiveType.Sphere);point.name="Vertex_"+source.name+"_"+i;point.transform.localScale=Vector3.one*.018f;UnityEngine.Object.DestroyImmediate(point.GetComponent<Collider>());point.GetComponent<Renderer>().sharedMaterial=pointMaterial;stage.RegisterVertexMarker(point.transform,i,source);}
            foreach(var r in actor.GetComponentsInChildren<Renderer>())r.enabled=false;
        }
        if(mode=="mesh"){
            stage.wireSources=actor.GetComponentsInChildren<SkinnedMeshRenderer>();stage.wireSurfaces=stage.wireSources.Select((s,i)=>AddWireMesh(s,folder,i)).ToArray();
            foreach(var r in actor.GetComponentsInChildren<Renderer>())r.enabled=false;
        }
        if(mode.StartsWith("water")){
            var water=new GameObject("Same_heightfield_water");water.transform.position=new Vector3(0,.03f,1.4f);var mf=water.AddComponent<MeshFilter>();mf.sharedMesh=MakeWaterMesh(129,3);AssetDatabase.CreateAsset(mf.sharedMesh,folder+"/WaterGrid.asset");
            stage.water=water.AddComponent<MeshRenderer>();stage.waterMaterial=new Material(Shader.Find("Yamyam/ShaderJourney/Water"));AssetDatabase.CreateAsset(stage.waterMaterial,folder+"/Water.mat");stage.water.sharedMaterial=stage.waterMaterial;
            stage.waveCompute=AssetDatabase.LoadAssetAtPath<ComputeShader>("Assets/ShaderJourney/ShaderJourneyWave.compute");
            camera.transform.position=new Vector3(2.7f,3.5f,-.8f);camera.transform.LookAt(water.transform.position);
        }
        // No Evaluate/Dispatch here: creation and capture are separate. The runner starts the clock after saving.
        EditorSceneManager.MarkSceneDirty(scene);EditorSceneManager.SaveScene(scene,folder+"/Stage.unity");return stage;
    }
    static GameObject Instance(string path,string name,Vector3 position,Quaternion rotation){var p=AssetDatabase.LoadAssetAtPath<GameObject>(path);if(!p)throw new FileNotFoundException(path);var go=(GameObject)PrefabUtility.InstantiatePrefab(p);go.name=name;go.transform.SetPositionAndRotation(position,rotation);return go;}
    static Bounds BoundsOf(GameObject go){var rs=go.GetComponentsInChildren<Renderer>();if(rs.Length==0)throw new InvalidOperationException("No visible geometry: "+go.name);var b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);return b;}
    static void NormalizeActor(GameObject go,float height){var b=BoundsOf(go);go.transform.localScale*=height/Math.Max(.001f,b.size.y);b=BoundsOf(go);go.transform.position+=new Vector3(0,-b.min.y,0);}
    static void FitBox(GameObject go,Vector3 size){var b=BoundsOf(go);go.transform.localScale=Vector3.Scale(go.transform.localScale,new Vector3(size.x/Math.Max(.001f,b.size.x),size.y/Math.Max(.001f,b.size.y),size.z/Math.Max(.001f,b.size.z)));b=BoundsOf(go);go.transform.position+=new Vector3(0,-b.min.y,0);}
    static int SelectArmVertex(SkinnedMeshRenderer skin){var w=skin.sharedMesh.boneWeights;var bones=skin.bones;int target=Array.FindIndex(bones,b=>b&&(b.name.ToLower().Contains("forearm")||b.name.ToLower().Contains("lowerarm")));if(target<0)return 0;for(int i=0;i<w.Length;i++)if((w[i].boneIndex0==target&&w[i].weight0>.3f)||(w[i].boneIndex1==target&&w[i].weight1>.3f))return i;return 0;}
    static Material AssetMaterial(string folder,string name,Color color){var m=new Material(Shader.Find("Yamyam/ShaderJourney/Surface"));m.SetFloat("_Mode",1);m.SetColor("_BaseColor",color);AssetDatabase.CreateAsset(m,folder+"/"+name+".mat");return m;}
    static void Cube(string name,Vector3 position,Vector3 scale,Color color,string folder){var go=GameObject.CreatePrimitive(PrimitiveType.Cube);go.name=name;go.transform.position=position;go.transform.localScale=scale;go.GetComponent<Renderer>().sharedMaterial=AssetMaterial(folder,name,color);}
    static MeshFilter AddWireMesh(SkinnedMeshRenderer skin,string folder,int part){
        // Persist the actual triangle edges; Evaluate updates positions from the same sampled skin pose.
        var mesh=new Mesh{name="Actual_triangle_topology_snapshot"};skin.BakeMesh(mesh);var tri=mesh.triangles;var lines=new int[tri.Length*2];
        for(int i=0;i<tri.Length;i+=3){int j=i*2;lines[j]=tri[i];lines[j+1]=tri[i+1];lines[j+2]=tri[i+1];lines[j+3]=tri[i+2];lines[j+4]=tri[i+2];lines[j+5]=tri[i];}
        mesh.SetIndices(lines,MeshTopology.Lines,0);AssetDatabase.CreateAsset(mesh,folder+"/Wire_"+part+".asset");var go=new GameObject("Actual_mesh_edges_sampled_pose");go.transform.SetPositionAndRotation(skin.transform.position,skin.transform.rotation);go.transform.localScale=skin.transform.lossyScale;var mf=go.AddComponent<MeshFilter>();mf.sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=AssetMaterial(folder,"Wire_"+part,new Color(.4f,.9f,.85f));skin.enabled=false;return mf;
    }
    static Mesh MakeWaterMesh(int size,float width){var v=new Vector3[size*size];var uv=new Vector2[v.Length];var tri=new List<int>();for(int z=0;z<size;z++)for(int x=0;x<size;x++){int i=z*size+x;uv[i]=new Vector2((float)x/(size-1),(float)z/(size-1));v[i]=new Vector3((uv[i].x-.5f)*width,0,(uv[i].y-.5f)*width);if(x<size-1&&z<size-1){tri.AddRange(new[]{i,i+size,i+1,i+1,i+size,i+size+1});}}var m=new Mesh{name="Water_Grid"};m.vertices=v;m.uv=uv;m.triangles=tri.ToArray();m.RecalculateNormals();m.RecalculateBounds();return m;}
}
#endif
