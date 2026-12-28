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
// A tiny orthographic stage for synchronized, frame-indexed effects tests.
// 1 unit = 100 pixels. The three draw groups are scenery, additive light and foreground.
internal static class EffectStage {
    internal const int Fps=60;
    internal static Camera cam;
    internal static StreamWriter meta;
    static Mesh mesh;
    static MeshRenderer face;
    static Material background,light,ink;
    static readonly List<V> points=new List<V>();
    static readonly List<Color> colors=new List<Color>();
    static readonly List<int>[] groups={new List<int>(),new List<int>(),new List<int>()};
    internal static int group;
    internal static Color C(int hex,float opacity=1){
        var c=new Color32((byte)(hex>>16),(byte)(hex>>8),(byte)hex,255);
        var result=((Color)c).linear; result.a=opacity;return result;
    }
    internal static V Ray(float degrees,float distance){
        float a=Deg2Rad*degrees;
        return new V(Cos(a)*distance,Sin(a)*distance);
    }
    static int Add(V p,Color c){points.Add(p);colors.Add(c);return points.Count-1;}
    static void Link(int a,int b,int c){var t=groups[group];t.Add(a);t.Add(b);t.Add(c);}
    internal static void Tri(V a,V b,V c,Color col)=>Link(Add(a,col),Add(b,col),Add(c,col));
    internal static void Quad(V a,V b,V c,V d,Color top,Color bottom){
        int i=Add(a,top);Add(b,top);Add(c,bottom);Add(d,bottom);
        Link(i,i+1,i+2);Link(i,i+2,i+3);
    }
    internal static void Area(float l,float b,float r,float t,Color top,Color bottom)=>
        Quad(new V(l,t),new V(r,t),new V(r,b),new V(l,b),top,bottom);
    internal static void Disc(V p,float rx,float ry,Color mid,Color edge){
        int center=Add(p,mid);
        for(int i=0;i<=64;i++){
            int k=Add(p+V.Scale(Ray(i*360f/64,1),new V(rx,ry)),edge);
            if(i>0)Link(center,k-1,k);
        }
    }
    internal static void Ring(V p,float r,float width,Color c){
        for(int i=0;i<96;i++){
            float a=i*3.75f;
            Quad(p+Ray(a,r),p+Ray(a+3.75f,r),p+Ray(a+3.75f,r-width),p+Ray(a,r-width),c,c);
        }
    }
    static void Set(){
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        if(QualitySettings.activeColorSpace!=ColorSpace.Linear)throw new InvalidOperationException("Use linear RGB");
        cam=new GameObject("Effects camera").AddComponent<Camera>();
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
        ink=New(3002,BlendMode.OneMinusSrcAlpha);
        var go=new GameObject("Test scene");
        mesh=new Mesh{name="Effect layers"};go.AddComponent<MeshFilter>().sharedMesh=mesh;
        face=go.AddComponent<MeshRenderer>();
        face.sharedMaterials=new[]{background,light,ink};
    }
    static void Clear(){
        points.Clear();colors.Clear();
        foreach(var t in groups)t.Clear();
    }
    internal static void Segment(V a,V b,float width,Color c){
        var d=b-a;
        var perp=new V(-d.y,d.x).normalized*(width/2);
        Quad(a+perp,b+perp,b-perp,a-perp,c,c);
    }
    static void Draw(){
        mesh.Clear();
        mesh.SetVertices(points);
        mesh.SetColors(colors);
        mesh.subMeshCount=groups.Length;
        for(int j=0;j<groups.Length;j++)mesh.SetTriangles(groups[j],j);
        mesh.RecalculateBounds();
    }
    internal static void Capture(string code,string key,string movie,string[] takes,string headings,Action<int,int> pose,int[] preview) {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use batch mode");
        if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
            throw new InvalidDataException("Set an unused take id");
        string folder="D:/YamyamProduction/sakurai-258/quality-20261220/captures/"+code+"-"+key;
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
        meta.WriteLine(headings);
        using var ffmpeg=new System.Diagnostics.Process();
        if(!pilot) {
            var path=Path.Combine(folder,movie);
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
            for(int k=0;k<takes.Length;k++) {
                for(int i=0;i<240;i++) {
                    if(pilot && Array.IndexOf(preview,i)<0)continue;
                    Clear();
                    group=0;
                    pose(k,i);
                    Draw();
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
        if(frames!=takes.Length*(pilot?preview.Length:240))throw new InvalidDataException("Wrong frame count");
        File.WriteAllText(Path.Combine(folder,"captured.txt"),
            $"{Application.unityVersion} {pipeline.name} {SystemInfo.graphicsDeviceName} {w}x{h} @ {Fps} {frames}");
    }
}
}

