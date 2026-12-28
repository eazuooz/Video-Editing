// F18. A small courier character for the mouth placement and deformation study.
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using V=UnityEngine.Vector3;
using static UnityEngine.Mathf;

namespace Yamyam.FaceStudy {
public static class YamCourier18 {
    const int W=1920,H=1080,Fps=60;
    const string OutRoot="D:/YamyamProduction/sakurai-258/quality-20261220/captures/";
    static readonly string[] Takes = {
        "Fixed","Moved","TurnFixed","TurnMoved","TurnAdaptive","Cells",
        "Narrow","TooWide","Creases","Clean","Quarter","Portrait"
    };
    static readonly Dictionary<int,Material> paint=new();
    static readonly List<Transform> eyes=new();
    static Transform actor,mouth,creases,gate,feather;
    static Transform lips,inside;
    static Camera cam;

    static Color Tint(int c)=>new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,255);
    static Transform Group(string id,Transform parent=null) {
        var t=new GameObject(id).transform;
        t.SetParent(parent,false);
        return t;
    }
    static Transform Part(string id,Transform parent,V p,V size,int rgb,float roll=0,
                          PrimitiveType primitive=PrimitiveType.Sphere) {
        var part=GameObject.CreatePrimitive(primitive);
        UnityEngine.Object.DestroyImmediate(part.GetComponent<Collider>());
        part.name=id;
        var t=part.transform;
        t.SetParent(parent,false);
        t.localPosition=p;t.localScale=size;
        t.localRotation=Quaternion.Euler(0,0,roll);
        if(!paint.TryGetValue(rgb,out var mat)){
            mat=new Material(Shader.Find("Universal Render Pipeline/Lit"));
            mat.SetColor("_BaseColor",Tint(rgb));
            mat.SetFloat("_Smoothness",.11f);
            paint.Add(rgb,mat);
        }
        part.GetComponent<Renderer>().sharedMaterial=mat;
        return t;
    }

    static void Model() {
        actor=Group("Pinecone post");
        const int umber=0x6d341f,fur=0xc57036,ink=0x301c2a,cream=0xffdeb0;
        Part("Coat",actor,new V(0,.62f,.1f),new V(1.35f,1.35f,1.2f),fur);
        Part("Bib",actor,new V(0,.62f,-.28f),new V(1.05f,1.06f,.52f),cream);
        Part("Plume",actor,new V(.89f,1.15f,.81f),new V(1.08f,2.42f,1.07f),umber,-30);
        Part("Pale tip",actor,new V(1.35f,1.99f,.82f),new V(.96f,1.08f,1.04f),cream,-30);
        Part("Scarf",actor,new V(0,1.08f,0),new V(1.78f,.49f,1.68f),0x0a737d);
        Part("Twist",actor,new V(.66f,1.08f,-.08f),new V(.62f,.46f,.49f),0x1d8486);
        Part("Scarf ends",actor,new V(1.019f,.984f,-.08f),new V(.96f,.34f,.29f),0x1d8486,-18);
        Part("Head",actor,new V(0,2.05f,0),new V(2.14f,1.93f,1.97f),fur);
        Part("Cheeks",actor,new V(0,1.80f,-.30f),new V(2.04f,1.36f,1.60f),cream);
        Part("Nose",actor,new V(0,1.91f,-1.095f),new V(.215f,.142f,.14f),ink);
        for(int i=-1;i<=1;i+=2) {
            Part("Paw",actor,new V(i*.47f,.086f,-.12f),new V(.58f,.31f,.85f),umber);
            Part("Mitten",actor,new V(i*.638f,.668f,-.15f),new V(.4f,.79f,.44f),umber,i*22);
            Part("Ear",actor,new V(i*.802f,2.799f,0),new V(.711f,1.12f,.46f),umber,-i*19);
            Part("Ear inside",actor,new V(i*.83f,2.83f,-.12f),new V(.491f,.80f,.30f),0xee9368,-i*19);
            var eye=Group("Eye",actor);
            eye.localPosition=new V(i*.706f,2.105f,-.757f);
            eye.localRotation=Quaternion.Euler(0,-i*42,0);
            eyes.Add(eye);
            Part("Pupil",eye,V.zero,new V(.175f,.31f,.107f),ink);
            Part("Gleam",eye,new V(-.027f,.071f,-.042f),new V(.061f,.068f,.03f),0xfff6db);
            Part("Blush",actor,new V(i*.907f,1.841f,-.66f),new V(.18f,.117f,.214f),0xfa9884);
            Part("Brow",actor,new V(i*.63f,2.411f,-.714f),new V(.21f,.062f,.097f),umber,i*13);
        }
        Part("Post cap",actor,new V(0,2.81f,-.18f),new V(1.88f,.892f,1.75f),0x136878,4);
        Part("Peak",actor,new V(.022f,2.58f,-.68f),new V(1.73f,.165f,1.24f),0x143e51,4);
        Part("Badge",actor,new V(0,2.864f,-1.03f),new V(.364f,.352f,.101f),0xe8aa46);
        Part("Badge inset",actor,new V(0,2.871f,-1.073f),new V(.243f,.225f,.069f),0xffda77);
        feather=Group("Sprig",actor);
        feather.localPosition=new V(-.407f,3.113f,-.268f);
        Part("Blade",feather,new V(-.22f,.16f,0),new V(.58f,.226f,.18f),0x619344,-36);
        Part("Blade",feather,new V(.084f,.168f,0),new V(.206f,.452f,.159f),0x93bb58,-34);
        mouth=Group("Expression",actor);
        lips=Part("Mouth",mouth,V.zero,V.one,0x512432);
        inside=Part("Tongue",mouth,V.zero,V.one,0xdf7060);
        creases=Group("Muzzle strokes",mouth);
        for(int side=-1;side<=1;side+=2)for(int k=0;k<2;k++) {
            Part("Line",creases,new V(.228f*side,.08f*k-.02f,.03f),
                 new V(.19f,.018f,.027f),umber,side*(k==1?23:-16));
        }
        gate=Group("Low gate");
        Part("Lintel",gate,new V(0,3.02f,0),new V(.68f,1.28f,4),0x263b4c,0,PrimitiveType.Cube);
        Part("Lower face",gate,new V(0,2.42f,0),new V(.682f,.08f,4.02f),0xf5bd5e,0,PrimitiveType.Cube);
        Part("Floor",gate,new V(0,-.187f,0),new V(16,.24f,4),0x263b4c,0,PrimitiveType.Cube);
    }
    static void Face(float angle,int shape) {
        float a=angle*Deg2Rad;
        mouth.localPosition=new V(-.973f*Sin(a),1.58f,-.3f-.765f*Cos(a));
        mouth.localRotation=Quaternion.Euler(-15,Atan2(.8f*Sin(a),1.02f*Cos(a))*Rad2Deg,0);
        float w=shape==0?.218f:shape==1?.205f:.329f,h=shape==0?.038f:shape==1?.145f:.261f;
        lips.localScale=new V(w,h,.061f);
        inside.gameObject.SetActive(shape!=0);
        inside.localScale=new V(w*.62f,h*.38f,.039f);
        inside.localPosition=new V(0,-h*.21f,-.022f);
    }

    static void Pose(int shot,int frame) {
        float t=frame/60f;
        float yaw=87;
        if(shot>=2 && shot<=4)yaw=87*(1-SmoothStep(0,1,(t-.42f)/3.09f));
        if(shot==5 || shot==10)yaw=52;
        if(shot==11)yaw=32*Sin(PI*.5f*t);
        bool wide=shot==6 || shot==7;
        float angle=shot==0 || shot==2 ? 0 : shot==3 ? 58 : yaw*.67f;
        int beat=frame%80;
        int shape=beat<12?0:beat<23?1:beat<41?2:beat<52?1:beat<61?0:beat<72?2:1;
        if(shot==5)shape=frame/80;
        if(shot==8 || shot==9)shape=2;
        if(wide)shape=1;
        Face(angle,shape);
        creases.gameObject.SetActive(shot==8);
        float blink=shot==5?1:1-.936f*Exp(-Pow((frame-151)/3.3f,2));
        foreach(var eye in eyes)eye.localScale=new V(1,blink,1);
        gate.gameObject.SetActive(wide);
        actor.localPosition=V.zero;
        actor.localScale=V.one;
        actor.localRotation=Quaternion.identity;
        feather.localRotation=Quaternion.Euler(0,0,7*Sin(4.2f*t));
        if(wide) {
            float x=-3.13f+t*1.57f;
            // Use a held silhouette while any part of the character crosses the lintel.
            float squeeze=shot==6?1-SmoothStep(0,1,(Abs(x)-1.58f)/.83f):0;
            float h=1-.374f*squeeze;
            actor.localScale=new V(1/Sqrt(h),h,1/Sqrt(h));
            // Move the height gauge, keeping the model planted on the test stand.
            gate.localPosition=new V(-x,0,0);
            actor.localRotation=Quaternion.Euler(0,-87,0);
            yaw=0;
        }
        var rot=Quaternion.Euler(wide?0:2,yaw,0);
        float radius=wide?10.5f:shot>=10?8.85f:6.74f;
        cam.transform.SetPositionAndRotation(new V(0,wide?1.905f:shot>=10?1.718f:2.08f,0)-rot*V.forward*radius,rot);
        cam.fieldOfView=26;
    }

    [MenuItem("Yamyam/Graphics/18 Build courier")]
    public static void Make() {
        if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        eyes.Clear();paint.Clear();Model();
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Tint(0xe7f5ff);
        RenderSettings.ambientEquatorColor=Tint(0xddcce2);
        RenderSettings.ambientGroundColor=Tint(0xe6a78b);
        RenderSettings.fog=false;RenderSettings.skybox=null;
        var sun=Group("Soft light").gameObject.AddComponent<Light>();
        sun.type=LightType.Directional;sun.color=Tint(0xffeedb);
        sun.intensity=1.19f;sun.shadows=LightShadows.None;
        sun.transform.rotation=Quaternion.Euler(32,43,0);
        RenderSettings.sun=sun;
        var side=Group("Rim").gameObject.AddComponent<Light>();
        side.type=LightType.Directional;side.intensity=.76f;
        side.color=Tint(0xffedcb);
        side.transform.rotation=Quaternion.Euler(22,208,0);
        cam=Group("Study camera").gameObject.AddComponent<Camera>();
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Tint(0xbee0e3);
        cam.allowHDR=false;cam.nearClipPlane=.05f;cam.farClipPlane=100;cam.aspect=W/(float)H;
        Pose(10,32);
    }

    public static void Record() {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use a separate batch job");
        string key=Environment.GetEnvironmentVariable("YAM_FACE_TAKE");
        if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
            throw new InvalidDataException("Set an unused take id");
        string folder=OutRoot+"F18-"+key;
        bool test=key.StartsWith("pilot");
        if(Directory.Exists(folder))throw new IOException("Existing take is protected");
        Directory.CreateDirectory(folder);
        Make();
        var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        rt.antiAliasing=4;
        if(!rt.Create())throw new IOException("Failed to create camera texture");
        var tex=new Texture2D(W,H,TextureFormat.RGBA32,false,false);
        var prev=RenderTexture.active;
        var pipeline=GraphicsSettings.currentRenderPipeline;
        if(!pipeline)throw new InvalidOperationException("Expected URP");
        using var meta=new StreamWriter(Path.Combine(folder,"shots.csv"));
        meta.WriteLine("shot,cut,startFrame,length");
        using var ffmpeg=new System.Diagnostics.Process();
        if(!test){
            var path=Path.Combine(folder,"faces.mp4");
            ffmpeg.StartInfo=new System.Diagnostics.ProcessStartInfo("ffmpeg",
                "-v error -nostdin -n -f rawvideo -pix_fmt rgba -s 1920x1080 -r 60 -i pipe:0 "+
                "-vf vflip -c:v libx264 -preset veryfast -threads 5 -crf 14 -pix_fmt yuv420p -movflags +faststart \""+path+"\"")
                {UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true};
            ffmpeg.Start();
        }
        int frames=0;
        try{
            cam.targetTexture=rt;
            cam.Render();
            for(int shot=0;shot<Takes.Length;shot++){
                meta.WriteLine($"{shot},{Takes[shot]},{shot*240},240");
                for(int i=0;i<240;i++){
                    if(test && !(i==4 || i==32 || i==119 || i==190 || i==219))continue;
                    Pose(shot,i);
                    cam.Render();
                    RenderTexture.active=rt;
                    tex.ReadPixels(new Rect(0,0,W,H),0,0,false);
                    if(test)File.WriteAllBytes(Path.Combine(folder,$"{shot:D2}_{i:D3}.png"),tex.EncodeToPNG());
                    else{
                        var bytes=tex.GetRawTextureData();
                        ffmpeg.StandardInput.BaseStream.Write(bytes,0,bytes.Length);
                    }
                    frames++;
                }
            }
        }finally{
            if(!test){
                ffmpeg.StandardInput.Close();
                ffmpeg.WaitForExit();
                if(ffmpeg.ExitCode!=0)throw new IOException("Video pipe failed");
            }
            cam.targetTexture=null;RenderTexture.active=prev;rt.Release();
        }
        if(frames!=(test?60:2880))throw new InvalidDataException("Wrong frame count");
        File.WriteAllText(Path.Combine(folder,"captured.txt"),
            $"{Application.unityVersion} {pipeline.name} {SystemInfo.graphicsDeviceName} {W}x{H} @ {Fps} {frames}");
    }
}
}
