// F20. Review actual KayKit animation frames at an identical pose clock from two cameras.
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using V=UnityEngine.Vector3;

namespace Yamyam.ArtReview {
public static class KnightStudy20 {
    const string Assets="Assets/ThirdParty/KayKitAdventurers/";
    const int Fps=60;
    const string Slice="1H_Melee_Attack_Slice_Diagonal";
    // Each view is a four-second study. Never write to the animation asset.
    static readonly string[] Takes={
        "Jump_Full_Long","Jump_Full_Long",Slice,Slice,
        "1H_Melee_Attack_Stab","1H_Melee_Attack_Stab","Jump_Land","1H_Melee_Attack_Chop",
        "Spellcast_Shoot","Hit_A","2H_Melee_Attack_Spin","2H_Melee_Attack_Spin",
        "Running_A","Block","Idle","Idle"
    };
    static readonly float[] View={16,87,18,87,10,87,87,87,-56,-83,18,87,87,-43,31,31};
    static Camera cam;
    static Light key, rim;
    static GameObject figure, prefab;
    static Dictionary<string,AnimationClip> clips;
    static AnimationClip clip;
    static Material costume;
    static Yamyam.Filming.SampledSkins skins;
    static StreamWriter meta;
    static Transform footL,footR,hand;
    static void Set(){
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        cam=new GameObject("Action camera").AddComponent<Camera>();
        cam.orthographic=true;cam.aspect=16/9f;
        cam.allowHDR=false;cam.nearClipPlane=.02f;cam.farClipPlane=80;
        cam.clearFlags=CameraClearFlags.SolidColor;
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.51f,.60f,.75f);
        RenderSettings.fog=false;RenderSettings.skybox=null;
        key=new GameObject("Sun").AddComponent<Light>();
        key.type=LightType.Directional;key.shadows=LightShadows.None;
        key.color=new Color(1,.92f,.82f);
        rim=new GameObject("Rim").AddComponent<Light>();
        rim.type=LightType.Directional;rim.color=new Color(.54f,.8f,1);
        rim.shadows=LightShadows.None;
        RenderSettings.sun=key;
        prefab=AssetDatabase.LoadAssetAtPath<GameObject>(Assets+"Knight.fbx");
        clips=AssetDatabase.LoadAllAssetsAtPath(Assets+"Knight.fbx")
            .OfType<AnimationClip>().Where(c=>!c.name.StartsWith("__preview__")).ToDictionary(c=>c.name);
        costume=new Material(Shader.Find("Universal Render Pipeline/Lit"));
        var map=AssetDatabase.LoadAssetAtPath<Texture2D>(Assets+"knight_texture.png");
        if(!prefab || !map)throw new FileNotFoundException(Assets);
        costume.SetTexture("_BaseMap",map);costume.SetFloat("_Smoothness",.21f);
    }
    static void Clear(){
        skins?.Dispose();skins=null;
        if(figure)UnityEngine.Object.DestroyImmediate(figure);
    }
    static void Select(int k){
        Clear();
        clip=clips[Takes[k]];
        figure=UnityEngine.Object.Instantiate(prefab);
        if(figure.TryGetComponent<Animator>(out var anim))anim.enabled=false;
        bool unarmed=k==8 || k==9;
        string blade=k==10||k==11?"2H_Sword":"1H_Sword";
        var parts=figure.GetComponentsInChildren<Transform>(true);
        foreach(var part in parts){
            if(part.name.Contains("Sword"))part.gameObject.SetActive(!unarmed && part.name==blade);
            if(part.name.Contains("Shield"))part.gameObject.SetActive(k==13 && part.name=="Round_Shield");
        }
        footL=parts.First(t=>t.name=="foot.l");
        footR=parts.First(t=>t.name=="foot.r");
        hand=parts.First(t=>t.name=="hand.r");
        foreach(var item in figure.GetComponentsInChildren<Renderer>(true)){
            if(item is SkinnedMeshRenderer sk)sk.updateWhenOffscreen=true;
            item.sharedMaterials=item.sharedMaterials.Select(m=>costume).ToArray();
        }
        var dir=Quaternion.Euler(0,View[k],0);
        key.transform.rotation=dir*Quaternion.Euler(35,-29,0);
        rim.transform.rotation=dir*Quaternion.Euler(18,144,0);
        key.intensity=k==14? .10f:1.45f;
        rim.intensity=k==14?0:1.75f;
        cam.backgroundColor=k==8?new Color32(236,230,206,255):new Color32(29,52,74,255);
        cam.orthographicSize=k<2?2.10f:k>=14?1.5f:1.62f;
        var center=new V(k==4||k==5||k==7||k==8? .45f:0,k<2?1.64f:1.16f,0);
        cam.transform.SetPositionAndRotation(center-dir*V.forward*7,dir);
    }
    static string Project(Transform bone){
        var q=cam.WorldToViewportPoint(bone.position);
        return FormattableString.Invariant($"{q.x*1920:F1},{(1-q.y)*1080:F1}");
    }
    static void Pose(int k,int i){
        float sec=clip.length*i/240f;
        clip.SampleAnimation(figure,sec);
        // A jump in place has no root travel. The level supplies a ballistic arc.
        float u=Mathf.Clamp01((sec-.25f)/1.55f);
        float height=k<2?4*.93f*u*(1-u):0;
        figure.transform.SetPositionAndRotation(V.up*height,Quaternion.Euler(0,180,0));
        if(i>=0)meta.WriteLine(FormattableString.Invariant($"{k},{clip.name},{clip.length:F4},{i},{sec:F5},{Project(footL)},{Project(footR)},{Project(hand)}"));
    }
    public static void Record() {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use batch mode");
        string key=Environment.GetEnvironmentVariable("YAM_KNIGHT_TAKE");
        if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
            throw new InvalidDataException("Set an unused take id");
        string folder="D:/YamyamProduction/sakurai-258/quality-20261220/captures/F20-"+key;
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
        meta.WriteLine("shot,clip,seconds,frame,t,footLX,footLY,footRX,footRY,handX,handY");
        using var ffmpeg=new System.Diagnostics.Process();
        if(!pilot) {
            var path=Path.Combine(folder,"knight.mp4");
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
        if(frames!=(pilot?80:3840))throw new InvalidDataException("Wrong frame count");
        File.WriteAllText(Path.Combine(folder,"captured.txt"),
            $"{Application.unityVersion} {pipeline.name} {SystemInfo.graphicsDeviceName} {w}x{h} @ {Fps} {frames}");
    }
}
}
