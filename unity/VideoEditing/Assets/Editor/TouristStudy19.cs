// F19. Sample PHILIPP's existing motion on the prefab's own humanoid avatar.
using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using V = UnityEngine.Vector3;

namespace Yamyam.OutlineStudy {
public static class TouristStudy19 {
    const string Folder = "Assets/ThirdParty/YamyamAssetLibrary/047-philipp-stylized-modular-low-poly-character/EmaceArt/Character#1 PHILIPP/Tourists/";
    const string CameraTake="idle_01_Cam", MapTake="sit_01_Map";
    const int Fps=60;
    static readonly string[] Takes={CameraTake,CameraTake,CameraTake,CameraTake,
        CameraTake,CameraTake,MapTake,MapTake,"walk_01","walk_01",CameraTake,CameraTake};
    static Camera cam;
    static GameObject figure;
    static Material silhouette;
    static PlayableGraph graph;
    static AnimationClipPlayable sampler;
    static readonly List<Material> owned=new();
    static Yamyam.Filming.SampledSkins skins;
    static StreamWriter meta;
    static Animator animator;
    static Renderer[] renderers;
    static readonly HashSet<string> Outfit = new(){
        "tourist_hat_02","I_tourist_bag_2","tourist_hair","tourist_beard_02",
        "tourist_trousers_01a","tourist_shirt_01b","tourist_Shoe_02a"
    };
    static readonly Dictionary<Renderer,Material[]> colors=new();

    static void Set() {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        cam=new GameObject("Outline camera").AddComponent<Camera>();
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color32(241,229,204,255);
        cam.aspect=16/9f;cam.orthographic=true;cam.orthographicSize=1.17f;
        cam.nearClipPlane=.04f;cam.farClipPlane=100;cam.allowHDR=false;
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.68f,.69f,.75f);
        RenderSettings.fog=false;RenderSettings.skybox=null;
        var key=new GameObject("Key light").AddComponent<Light>();
        key.type=LightType.Directional;key.intensity=1.22f;key.shadows=LightShadows.None;
        key.transform.rotation=Quaternion.Euler(38,-32,0);
        RenderSettings.sun=key;
        silhouette=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
        silhouette.SetColor("_BaseColor",new Color32(29,35,48,255));
    }

    static GameObject Load(string clip) {
        string path=Folder+"Prefabs/EA_C_Tourist_"+clip+".prefab";
        var asset=AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if(asset==null)throw new FileNotFoundException(path);
        var copy=UnityEngine.Object.Instantiate(asset);
        copy.transform.SetPositionAndRotation(V.zero,Quaternion.Euler(0,180,0));
        return copy;
    }

    static Material Output(Material source,bool dark) {
        if(dark)return silhouette;
        if(!source)throw new InvalidDataException("Missing outfit material");
        if(source.shader.name.StartsWith("Universal Render Pipeline/"))return source;
        var mat=new Material(Shader.Find("Universal Render Pipeline/Lit"));
        mat.SetTexture("_BaseMap",source.mainTexture);
        if(source.HasProperty("_Color"))mat.SetColor("_BaseColor",source.color);
        mat.SetFloat("_Smoothness",.12f);
        owned.Add(mat);
        return mat;
    }

    static void Clear() {
        if(graph.IsValid())graph.Destroy();
        skins?.Dispose();skins=null;
        if(figure)UnityEngine.Object.DestroyImmediate(figure);
        foreach(var mat in owned)UnityEngine.Object.DestroyImmediate(mat);
        owned.Clear();colors.Clear();
    }

    static void Select(int shot) {
        Clear();
        string key=Takes[shot];
        figure=Load(key);
        var clip=AssetDatabase.LoadAssetAtPath<AnimationClip>(Folder+"Animations_Humanoid/Tourist_"+key+".anim");
        animator=figure.GetComponentInChildren<Animator>();
        if(!clip || !animator || !animator.isHuman || !animator.avatar || !animator.avatar.isValid)
            throw new InvalidOperationException("Verify the imported avatar and animation "+key);
        animator.cullingMode=AnimatorCullingMode.AlwaysAnimate;
        animator.runtimeAnimatorController=null;
        animator.applyRootMotion=false;
        animator.Rebind();
        bool dark=(shot%2==1 && shot<10) || shot==10;
        renderers=figure.GetComponentsInChildren<Renderer>(true);
        foreach(var item in renderers) {
            if(item is SkinnedMeshRenderer skin)skin.updateWhenOffscreen=true;
            colors[item]=item.sharedMaterials.Select(m=>Output(m,dark)).ToArray();
        }
        graph=PlayableGraph.Create("PHILIPP "+key);
        graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
        sampler=AnimationClipPlayable.Create(graph,clip);
        sampler.SetApplyFootIK(false);
        var output=AnimationPlayableOutput.Create(graph,"Original clip",animator);
        output.SetSourcePlayable(sampler);
        graph.Play();
        meta.WriteLine($"{shot},{key},{clip.length:F4},{dark},{string.Join(";",renderers.Select(r=>r.name))}");
    }

    static void Pose(int shot,int i) {
        float sec=i/(float)Fps;
        double phase=shot==2 || shot==3 ? 5.6 : shot==6 || shot==7 ? sec+1.5 :
            shot==8||shot==9 ? sec : sec+4.2;
        sampler.SetTime(phase);graph.Evaluate(0);
        // The original clips key clothing visibility. Compare gestures with one wardrobe.
        foreach(var item in renderers) {
            string id=item.name;
            if((id.StartsWith("tourist_") || id.StartsWith("I_"))
                    && id!="tourist_tezt" && id!="tourist_eyes" && id!="tourist_eyebrows" && id!="tourist_teeth") {
                bool show=Outfit.Contains(id) || ((shot==6||shot==7) ? id=="I_Map" : id=="I_tourist_photo_camera");
                if((shot==4 || shot==5 || shot>=10) && id=="I_tourist_bag_2")show=false;
                if(shot>=10 && id=="tourist_hat_02")show=false;
                item.gameObject.SetActive(show);
            }
            if(item.gameObject.activeInHierarchy)item.sharedMaterials=colors[item];
        }
        float angle=shot==2 || shot==3 ? 25+67*Mathf.SmoothStep(0,1,i/239f):
            shot==6 || shot==7 ? -58 : shot==8 || shot==9 ? 72 : 78;
        var dir=Quaternion.Euler(0,angle,0);
        cam.transform.SetPositionAndRotation(new V(0,(shot==6 || shot==7) ? .72f : .97f,0)-dir*V.forward*5,dir);
    }
    public static void Record() {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use batch mode");
        string key=Environment.GetEnvironmentVariable("YAM_TOURIST_TAKE");
        if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
            throw new InvalidDataException("Set an unused take id");
        string folder="D:/YamyamProduction/sakurai-258/quality-20261220/captures/F19-"+key;
        bool pilot=key.StartsWith("pilot");
        if(Directory.Exists(folder))throw new IOException("Existing take is protected");
        Directory.CreateDirectory(folder);
        Set();
        const int w=1920,h=1080;
        var rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        rt.antiAliasing=4;
        if(!rt.Create())throw new IOException("No camera target");
        var old=RenderTexture.active;
        var tex=new Texture2D(w,h,TextureFormat.RGBA32,false,false);
        var pipeline=GraphicsSettings.currentRenderPipeline;
        if(!pipeline)throw new InvalidOperationException("Expected URP");
        using var list=new StreamWriter(Path.Combine(folder,"shots.csv"));
        meta=list;
        meta.WriteLine("shot,take,lengthSeconds,silhouette,meshes");
        using var ffmpeg=new System.Diagnostics.Process();
        if(!pilot) {
            var path=Path.Combine(folder,"poses.mp4");
            ffmpeg.StartInfo=new System.Diagnostics.ProcessStartInfo("ffmpeg",
                "-v error -nostdin -n -f rawvideo -pix_fmt rgba -s 1920x1080 -r 60 -i pipe:0 "+
                "-vf vflip -c:v libx264 -preset veryfast -threads 5 -crf 14 -pix_fmt yuv420p -movflags +faststart \""+path+"\"")
                {UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true};
            ffmpeg.Start();
        }
        int frames=0;
        try {
            cam.targetTexture=rt;
            cam.Render();
            for(int k=0;k<Takes.Length;k++) {
                Select(k);
                skins=new Yamyam.Filming.SampledSkins(figure);
                // Let activation curves settle before reading the first displayed frame.
                Pose(k,0);cam.Render();
                Pose(k,0);cam.Render();
                for(int i=0;i<240;i++) {
                    if(pilot && i!=0 && i!=50 && i!=96 && i!=142 && i!=211)continue;
                    Pose(k,i);
                    skins.Refresh();
                    cam.Render();
                    RenderTexture.active=rt;
                    tex.ReadPixels(new Rect(0,0,w,h),0,0,false);
                    if(pilot)File.WriteAllBytes(Path.Combine(folder,$"{k:D2}_{i:D3}.png"),tex.EncodeToPNG());
                    else{
                        byte[] data=tex.GetRawTextureData();
                        ffmpeg.StandardInput.BaseStream.Write(data,0,data.Length);
                    }
                    frames++;
                }
            }
        }finally{
            Clear();
            if(!pilot){
                ffmpeg.StandardInput.Close();
                ffmpeg.WaitForExit();
                if(ffmpeg.ExitCode!=0)throw new IOException("Encoding failed");
            }
            cam.targetTexture=null;RenderTexture.active=old;rt.Release();
        }
        if(frames!=(pilot?60:2880))throw new InvalidDataException("Wrong frame count");
        File.WriteAllText(Path.Combine(folder,"captured.txt"),
            $"{Application.unityVersion} {pipeline.name} {SystemInfo.graphicsDeviceName} {w}x{h} @ {Fps} {frames}");
    }
}
}
