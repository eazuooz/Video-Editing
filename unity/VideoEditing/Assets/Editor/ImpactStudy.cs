// H01. Matched frames of the same collision with independently switchable light and ink.
using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using V=UnityEngine.Vector3;
using static UnityEngine.Mathf;

namespace Yamyam.Effects {
public static class ImpactStudy {
    const int Fps=60;
    const int Contact=38;
    static Camera cam;
    static StreamWriter meta;
    // Each take contains two identical 120-frame actions, followed by an explicit cut.
    static readonly string[] Takes={"none","nightGlow","dayGlow","dayWash","nightWash","dayColor",
        "dayInk","nightInk","dayRound","dayPoint","alpha","add","dayShape","inkOnly"};
    static Mesh mesh;
    static MeshRenderer face;
    static Material background,light,half,ink;
    static readonly List<V> points=new List<V>();
    static readonly List<Color> colors=new List<Color>();
    static readonly List<int>[] groups={new List<int>(),new List<int>(),new List<int>()};
    static int group;
    static bool day;
    static Color C(int hex,float opacity=1){
        var c=new Color32((byte)(hex>>16),(byte)(hex>>8),(byte)hex,255);
        var result=((Color)c).linear; result.a=opacity;return result;
    }
    static V Ray(float degrees,float distance){
        float a=Deg2Rad*degrees;
        return new V(Cos(a)*distance,Sin(a)*distance);
    }
    static int Add(V p,Color c){points.Add(p);colors.Add(c);return points.Count-1;}
    static void Link(int a,int b,int c){var t=groups[group];t.Add(a);t.Add(b);t.Add(c);}
    static void Tri(V a,V b,V c,Color col)=>Link(Add(a,col),Add(b,col),Add(c,col));
    static void Quad(V a,V b,V c,V d,Color top,Color bottom){
        int i=Add(a,top);Add(b,top);Add(c,bottom);Add(d,bottom);
        Link(i,i+1,i+2);Link(i,i+2,i+3);
    }
    static void Area(float l,float b,float r,float t,Color top,Color bottom)=>
        Quad(new V(l,t),new V(r,t),new V(r,b),new V(l,b),top,bottom);
    static void Disc(V p,float rx,float ry,Color mid,Color edge){
        int center=Add(p,mid);
        for(int i=0;i<=64;i++){
            int k=Add(p+V.Scale(Ray(i*360f/64,1),new V(rx,ry)),edge);
            if(i>0)Link(center,k-1,k);
        }
    }
    static void Ring(V p,float r,float width,Color c){
        for(int i=0;i<96;i++){
            float a=i*3.75f;
            Quad(p+Ray(a,r),p+Ray(a+3.75f,r),p+Ray(a+3.75f,r-width),p+Ray(a,r-width),c,c);
        }
    }
    static void Set(){
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        if(QualitySettings.activeColorSpace!=ColorSpace.Linear)throw new InvalidOperationException("Use linear RGB");
        cam=new GameObject("Impact camera").AddComponent<Camera>();
        cam.transform.position=new V(0,0,-10);
        cam.orthographic=true; cam.aspect=16/9f; cam.orthographicSize=5.4f;
        cam.allowHDR=false;cam.clearFlags=CameraClearFlags.SolidColor;
        var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/InkAndLight.shader");
        if(shader==null||!shader.isSupported||ShaderUtil.ShaderHasError(shader))throw new IOException("Check shader");
        Material New(int q,BlendMode dst){
            var m=new Material(shader);m.renderQueue=q;
            m.SetFloat("_Src",(int)BlendMode.SrcAlpha);m.SetFloat("_Dst",(int)dst);return m;
        }
        background=New(3000,BlendMode.OneMinusSrcAlpha);
        light=New(3001,BlendMode.One);
        half=New(3001,BlendMode.OneMinusSrcAlpha);
        ink=New(3002,BlendMode.OneMinusSrcAlpha);
        var go=new GameObject("Crystal valley");
        mesh=new Mesh{name="Impact planes"};go.AddComponent<MeshFilter>().sharedMesh=mesh;
        face=go.AddComponent<MeshRenderer>();
    }
    static void Select(int k){
        day=!Takes[k].StartsWith("night");
        face.sharedMaterials=new[]{background,k==10?half:light,ink};
    }
    static void Clear(){
        points.Clear();colors.Clear();
        foreach(var t in groups)t.Clear();
    }
    static void Valley(float t){
        group=0;
        var sky=C(day?0x83cbeb:0x0b123b);
        var low=C(day?0xffecc4:0x7574bb);
        Area(-10,-1,10,5.6f,sky,low);Area(-10,-5.6f,10,-1,low,low);
        V sun=new V(-5.9f,2.65f);
        Disc(sun,2.6f,2.6f,C(0xffedb4,.4f),C(0xffebbb,0));
        Disc(sun,.71f,.71f,C(0xfffae5),C(0xffedc8));
        if(!day)for(int i=0;i<66;i++){
            V p=new V(Sin(123.7f*i)*9.6f,1.8f+3.4f*Cos(i*14.3f));
            float w=.024f+.017f*Sin(i+t*PI);
            Tri(p+new V(-w,0),p+new V(0,w),p+new V(w,-w),C(0xfff0df,.84f));
        }
        Color cloud=C(day?0xfffff4:0x6463a5,.66f);
        for(int i=0;i<7;i++){
            float x=-10+i*3.3f+.12f*Sin(PI*t+i),y=2.65f+1.2f*Sin(2.8f*i);
            Disc(new V(x,y),1.45f,.115f,cloud,cloud);
            Disc(new V(x+.27f,y+.055f),.68f,.18f,cloud,cloud);
        }
        for(int layer=0;layer<3;layer++){
            Color back=C(day?new[]{0x96c0cd,0x638c9f,0x32626a}[layer]:new[]{0x515685,0x333e66,0x232646}[layer]);
            Color slope=Color.Lerp(back,sky,.15f);
            for(int j=-5;j<=5;j++){
                float x=2.8f*j+layer*.8f, y=-1.7f-layer*.96f+.027f*x*x+.55f*Sin(j*26.4f+layer);
                var p=new V(x,y);V b=new V(x-.8f,-6);
                Tri(p,p+new V(-5,-4.8f),b,slope);
                Tri(p,b,p+new V(5,-4.8f),back);
                if(layer==0)Tri(p,p+new V(-.69f,-.665f),p+new V(.56f,-.54f),C(0xfff8eb,.58f));
            }
        }
        Color pine=C(day?0x173c49:0x0d1733);
        for(int j=-27;j<=27;j++){
            float x=j*.4f+.15f*Sin(j*6),y=-4.9f+.025f*x*x+.63f*Sin(7.43f*j);
            for(int l=0;l<4;l++){
                V p=new V(x,y-l*.54f);
                float w=.28f+.145f*l;
                Tri(p,p+new V(-w,-1.2f),p+new V(w,-1.2f),pine);
            }
        }
    }
    static void Crystal(float t,float s) {
        float recoil=s<0?0:1.8f*Sin(s*6)*Exp(-s*5);
        V p=new V(.93f+recoil,.10f*Sin(t*PI-Contact*PI/60)+.32f*recoil);
        V high=p+new V(0,1.34f),right=p+new V(.93f,0),bottom=p+new V(0,-1.34f),left=p-new V(.93f,0);
        Color edge=C(0x241748);
        Quad(p+(high-p)*1.08f,p+(right-p)*1.08f,p+(bottom-p)*1.08f,p+(left-p)*1.08f,edge,edge);
        V a=p+new V(-.32f,.24f),b=p+new V(.34f,.24f),d=p+new V(0,-.61f);
        Tri(high,left,a,C(0xb2fffb));Tri(high,a,b,C(0x5fdde7));Tri(high,b,right,C(0x2696c9));
        Tri(left,a,d,C(0x288bc3));Tri(a,b,d,C(0x3fcbdc));Tri(b,right,d,C(0x346ac1));
        Tri(d,left,bottom,C(0x3356a6));Tri(d,right,bottom,C(0x193672));
        Tri(high,high+new V(-.23f,-.7f),high+new V(-.23f,-.39f),C(0xffffff));
        if(s>=0 && s<.09f)Quad(high,right,bottom,left,C(0xffffff,1-s*11),C(0xffffff,1-s*11));
    }
    static void Arrow(float x){
        V tip=new V(x,0);
        Tri(tip,tip+new V(-7,.06f),tip+new V(-5.8f,-.12f),C(0xff8731,.8f));
        Tri(tip,tip+new V(-1.3f,.36f),tip+new V(-1.3f,-.36f),C(0x682746));
        Tri(tip-new V(.14f,0),tip+new V(-1.19f,.258f),tip+new V(-1.19f,-.258f),C(0xff9143));
        Tri(tip-new V(.27f,0),tip+new V(-1.1f,.136f),tip+new V(-1.1f,-.136f),C(0xfffaab));
    }
    static void LightPass(float s,int k){
        group=1;
        float fade=Clamp01(1-s*1.24f),rad=1-Exp(-s*8);
        bool wash=k==3||k==4;
        float extent=.5f+rad*3.6f;
        if(k==10 || k==11){
            for(int j=0;j<3;j++){
                var c=C(0xff7338,.55f*fade);
                Disc(new V((j-1)*.98f,0),extent*.5f,extent*.5f,c,c);
            }
            return;
        }
        if(k==0||k==13)return;
        Disc(V.zero,extent*1.2f,extent,C(0xff9a66,fade*.86f),C(0xff8227,0));
        if(wash)for(int i=0;i<5;i++)Disc(Ray(i*72,.8f*rad),extent*1.23f,extent*1.1f,C(0xffede4,.88f*fade),C(0xfff0ca,0));
        float r=.46f+rad*2.15f;
        Ring(V.zero,r,.21f*fade,C(0xffd768,fade*.87f));
        if(k==8||k==9){
            Ring(V.zero,r*.64f,.09f*fade,C(0xffe3a0,fade));
            Disc(V.zero,.47f,.47f,C(0xffffe2,fade),C(0xffd68f,fade));
            return;
        }
        for(int i=0;i<18;i++){
            float a=i*137.5f;
            V p=Ray(a,(.66f+rad*3.1f)*(.76f+.29f*Sin(i*44.5f)))+new V(0,-s*s*4);
            V w=Ray(a+90,.08f*fade);
            Tri(p+w,p-w,p-Ray(a,.92f*fade),C(0xffb443,fade));
        }
        Disc(V.zero,.82f*fade,.82f*fade,C(0xffffee,fade),C(0xffd0a3,0));
    }
    static void InkPass(float s,int k){
        if(k<5||k==8||k==10||k==11)return;
        group=2;
        float fade=Clamp01(1-s*1.62f),rad=1-Exp(-s*15);
        if(fade<=0)return;
        bool dark=k!=5 && k!=12;
        bool direct=k==9;
        Color edge=C(0x421435,Clamp01(3*fade));
        for(int i=0;i<(direct?1:9);i++){
            float angle=direct?6:i*40f+6f+8f*Sin(i*3);
            float distance=direct?4.08f:(i==0?4.22f:2.66f+.76f*Cos(i*11.4f));
            V u=Ray(angle,1),v=Ray(angle+90,1);
            float start=direct?0:.15f+1.44f*(1-fade);
            float len=(.62f+rad)*distance*.68f;
            float wide=(direct?.42f:.36f)*fade;
            V tip=u*len,tail=u*start;
            V shoulder=u*(start+Max(.14f,len-start)*.28f);
            if(dark)Quad(tail-u*.19f,shoulder+v*wide*1.47f,tip+u*.18f,shoulder-v*wide*1.47f,edge,edge);
            if(k!=13)Quad(tail,shoulder+v*wide,tip,shoulder-v*wide,C(0xff6725,Clamp01(fade*1.6f)),C(0xffcf38,Clamp01(fade*1.6f)));
        }
        if(k==13)return;
        Color core=C(0xfff9c2,Clamp01(3*fade));
        if(!direct)Disc(V.zero,.56f*fade,.56f*fade,core,core);
        Tri(new V(-1.28f*fade,.13f*fade),new V(-.7f*fade,-.265f*fade),new V(2.6f*fade,.21f*fade),core);
    }
    static void Pose(int k,int i){
        Clear();
        int f=i%120;
        float t=f/(float)Fps,s=(f-Contact)/(float)Fps;
        Valley(t);Crystal(t,s);
        if(f<Contact)Arrow(16*s);
        else {LightPass(s,k);InkPass(s,k);}
        mesh.Clear();
        mesh.SetVertices(points);mesh.SetColors(colors);mesh.subMeshCount=groups.Length;
        for(int j=0;j<groups.Length;j++)mesh.SetTriangles(groups[j],j);
        mesh.RecalculateBounds();
        meta.WriteLine($"{k},{Takes[k]},{i},{f},{f-Contact},{groups[1].Count/3},{groups[2].Count/3}");
    }
    public static void Record() {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use batch mode");
        string key=Environment.GetEnvironmentVariable("YAM_IMPACT_TAKE");
        if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
            throw new InvalidDataException("Set an unused take id");
        string folder="D:/YamyamProduction/sakurai-258/quality-20261220/captures/H01-"+key;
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
        meta.WriteLine("shot,name,frame,phase,relative,light,ink");
        using var ffmpeg=new System.Diagnostics.Process();
        if(!pilot) {
            var path=Path.Combine(folder,"impact.mp4");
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
                    if(pilot && i!=31 && i!=38 && i!=46 && i!=56 && i!=67)continue;
                    Pose(k,i);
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
        if(frames!=(pilot?70:3360))throw new InvalidDataException("Wrong frame count");
        File.WriteAllText(Path.Combine(folder,"captured.txt"),
            $"{Application.unityVersion} {pipeline.name} {SystemInfo.graphicsDeviceName} {w}x{h} @ {Fps} {frames}");
    }
}
}
