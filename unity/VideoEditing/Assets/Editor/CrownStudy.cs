// H02. Compare depth and camera-dependent crown height on an existing woodcutting animation.
using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using V=UnityEngine.Vector3;
using static UnityEngine.Mathf;
namespace Yamyam.Effects {
public static class CrownStudy {
    const string PathRoot="Assets/ThirdParty/YamyamAssetLibrary/006-slavic-medieval-villagers-modular-low-poly-characters/EmaceArt/Slavic World/Slavic Characters/Character#2/";
    const int Fps=60;
    static readonly string[] Takes={"plain","even","short","backEven","backShort","orbitEven","orbitShort","highSide","lowSide","empty","emptyHigh","clearManual"};
    const int Count=22;
    static Yamyam.Filming.SampledSkins skins;
    static StreamWriter meta;
    static Camera cam;
    static GameObject figure,platform;
    static Transform axe,head,hand;
    static AnimationClip clip;
    static readonly Transform[] rays=new Transform[Count];
    static Light sun,rim;
    static float height,ground;
    static V origin;
    static Material Lit(Color color){
        var m=new Material(Shader.Find("Universal Render Pipeline/Lit"));
        m.SetColor("_BaseColor",color);m.SetFloat("_Smoothness",.25f);return m;
    }
    static T Load<T>(string name) where T:UnityEngine.Object{
        var a=AssetDatabase.LoadAssetAtPath<T>(PathRoot+name);
        if(!a)throw new FileNotFoundException(name);
        return a;
    }
    static Material Costume(string tex){
        var m=Lit(Color.white);
        m.SetTexture("_BaseMap",Load<Texture2D>("Textures/"+tex+".png"));return m;
    }
    static void Set(){
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        cam=new GameObject("Observer").AddComponent<Camera>();
        cam.orthographic=true;cam.aspect=16/9f;cam.allowHDR=false;
        cam.nearClipPlane=.02f;cam.farClipPlane=150;
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color32(25,36,57,255);
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.61f,.72f,.8f);
        RenderSettings.fog=false; RenderSettings.skybox=null;
        sun=new GameObject("Sun").AddComponent<Light>();
        sun.type=LightType.Directional;sun.color=new Color(1,.92f,.83f);sun.intensity=1.48f;
        sun.shadows=LightShadows.None;RenderSettings.sun=sun;
        rim=new GameObject("Backlight").AddComponent<Light>();
        rim.type=LightType.Directional;rim.color=new Color(.39f,.68f,1);rim.intensity=1.95f;
        rim.shadows=LightShadows.None;
        figure=UnityEngine.Object.Instantiate(Load<GameObject>("Prefabs/EA_C_Villager_Male_01_PRE.prefab"));
        if(figure.TryGetComponent<Animator>(out var anim))anim.enabled=false;
        clip=Load<AnimationClip>("Animations/Villager_male_cut_tree.anim");
        var parts=figure.GetComponentsInChildren<Transform>(true);
        foreach(var part in parts)if(part.name.StartsWith("I_"))part.gameObject.SetActive(part.name=="I_Villager_Axe_01a");
        axe=parts.First(x=>x.name=="I_Villager_Axe_01a");
        hand=parts.First(x=>x.name=="Humanoid|hand.R");
        head=parts.First(x=>x.name=="Humanoid|head");
        var cloth=Costume("EA_Character_Male_Villager_palette");
        var tool=Costume("EA_Items_Male_Villager_Palette");
        foreach(var item in figure.GetComponentsInChildren<Renderer>(true)){
            if(item is SkinnedMeshRenderer sk)sk.updateWhenOffscreen=true;
            item.sharedMaterials=item.sharedMaterials.Select(m=>item.name.StartsWith("I_")?tool:cloth).ToArray();
        }
        Sample(0);
        var left=parts.First(x=>x.name=="Humanoid|foot.L");
        var right=parts.First(x=>x.name=="Humanoid|foot.R");
        origin=(left.position+right.position)/2;
        height=(head.position.y-origin.y)*1.25f;
        if(height<=.001f)throw new Exception("Check avatar scale");
        ground=origin.y-.055f*height;
        origin.y=ground;
        platform=GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        platform.transform.position=origin-V.up*height*.08f;
        platform.transform.localScale=new V(2.28f,.079f,2.28f)*height;
        platform.GetComponent<Renderer>().sharedMaterial=Lit(new Color32(77,94,127,255));
        BuildRays();
        skins=new Yamyam.Filming.SampledSkins(figure);
    }
    static void Sample(float seconds){
        clip.SampleAnimation(figure,seconds);
        figure.transform.SetPositionAndRotation(V.zero,Quaternion.Euler(0,180,0));
    }
    static void BuildRays(){
        var mat=new[]{Lit(new Color32(52,203,233,255)),Lit(new Color32(27,103,236,255)),Lit(new Color32(129,251,255,255))};
        foreach(var m in mat){m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",m.GetColor("_BaseColor")*.58f);}
        var shard=new Mesh{name="Tapered magic shard"};
        V a=new V(-1,0,0),b=new V(0,0,-.8f),c=new V(1,0,0),d=new V(0,0,.8f),tip=new V(.19f,1,.74f);
        shard.vertices=new V[]{a,b,tip,b,c,tip,c,d,tip,d,a,tip};
        shard.subMeshCount=3;
        shard.SetTriangles(new[]{0,2,1,6,8,7},0);shard.SetTriangles(new[]{3,5,4},1);
        shard.SetTriangles(new[]{9,11,10},2);
        shard.RecalculateNormals();
        for(int j=0;j<Count;j++){
            var part=new GameObject("Ray "+j);
            part.AddComponent<MeshFilter>().sharedMesh=shard;
            part.AddComponent<MeshRenderer>().sharedMaterials=mat;
            rays[j]=part.transform;
        }
    }
    static void Clear(){skins?.Dispose();skins=null;}
    static void Select(int k){
        figure.SetActive(k!=9&&k!=10);
        foreach(var ray in rays)ray.gameObject.SetActive(k!=0);
    }
    static string Project(V p){
        var v=cam.WorldToViewportPoint(p);
        return FormattableString.Invariant($"{v.x*1920:F2},{(1-v.y)*1080:F2}");
    }
    static void Pose(int k,int i){
        float sec=clip.length*((i%120)/120f);
        if(figure.activeSelf)Sample(sec);
        bool low=k==2||k==4||k==6||k==8;
        float angle=k==5||k==6? -42+360*i/240f:k==3||k==4?241:k==7||k==8?96:61;
        var dir=Quaternion.Euler(7,angle,0);
        cam.orthographicSize=height*.87f;
        V center=origin+height*.56f*V.up;
        cam.transform.SetPositionAndRotation(center-dir*V.forward*height*4,dir);
        sun.transform.rotation=Quaternion.Euler(33,-28,0);
        rim.transform.rotation=Quaternion.Euler(22,145,0);
        float peak=0,min=1.6f;
        for(int j=0;j<rays.Length;j++){
            var spin=Quaternion.Euler(0,360f*j/rays.Length,0);
            V radial=spin*V.forward;
            float depth=V.Dot(radial,cam.transform.forward);
            float h=1.095f+.10f*Cos(PI*j)+.06f*Sin(i*PI/20+j*.85f);
            if(low)h*=.13f+.87f*SmoothStep(0,1,InverseLerp(-.43f,.56f,depth));
            if(k==11 && depth<0)h=0;
            if(k==10)h*=.62f;
            peak=Max(peak,h); min=Min(min,h);
            rays[j].SetPositionAndRotation(origin+height*.77f*radial,spin);
            rays[j].localScale=new V(.242f,h,.14f)*height;
        }
        meta.WriteLine(FormattableString.Invariant($"{k},{Takes[k]},{i},{sec:F5},{angle:F2},{height:F4},{min:F3},{peak:F3},{Project(head.position)},{Project(hand.position)}"));
    }
    public static void Record() {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use batch mode");
        string key=Environment.GetEnvironmentVariable("YAM_CROWN_TAKE");
        if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
            throw new InvalidDataException("Set an unused take id");
        string folder="D:/YamyamProduction/sakurai-258/quality-20261220/captures/H02-"+key;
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
        meta.WriteLine("shot,mode,frame,t,angle,height,low,peak,headX,headY,toolX,toolY");
        using var ffmpeg=new System.Diagnostics.Process();
        if(!pilot) {
            var path=Path.Combine(folder,"crown.mp4");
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
                for(int i=0;i<240;i++) {
                    if(pilot && i!=0 && i!=20 && i!=40 && i!=60 && i!=90)continue;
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
