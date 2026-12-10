#if UNITY_EDITOR
using System;
using System.IO;
using System.Diagnostics;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Yamyam.ShaderJourney;

public static class ShaderJourneyMovieCapture
{
    const string Work="D:/YamyamProduction/reference-video-20261210/analysis-v1";
    [Serializable] public class Request {public string mode; public float duration=6;}
    [Serializable] public class Queue {public Request[] requests;}
    public static void FinishSurfaceShots()
    {
        ShaderJourneyCapture.ConfigurePipeline();
        foreach(string mode in new[]{"surface","solid"}){
            var stage=ShaderJourneyBuilder.Build(mode);AssetDatabase.SaveAssets();
            stage.Evaluate(1.1);ShaderJourneyCapture.Capture(stage.shotCamera,Work+"/unity-review-v2/"+mode+".png");
            Capture(stage,new Request{mode=mode,duration=8});
        }
        EditorApplication.Exit(0);
    }
    public static void Run()
    {
        var root=Path.GetFullPath(Application.dataPath).Replace('\\','/');
        if(!root.Equals(Work+"/LocalUnity/Assets",StringComparison.OrdinalIgnoreCase))throw new InvalidOperationException("Isolated project required");
        var q=JsonUtility.FromJson<Queue>(File.ReadAllText(Work+"/motion-requests.json"));
        ShaderJourneyCapture.ConfigurePipeline();
        Directory.CreateDirectory(Work+"/unity-motion");
        foreach(var item in q.requests){
            if(string.IsNullOrEmpty(item.mode)||Array.IndexOf(ShaderJourneyBuilder.Modes,item.mode)<0)throw new InvalidOperationException("Unknown shot");
            EditorSceneManager.OpenScene("Assets/VideoScenes/ShaderJourney/"+item.mode+"/Stage.unity");
            var stage=UnityEngine.Object.FindAnyObjectByType<ShaderJourneyStage>();
            Capture(stage,item);
        }
        File.WriteAllText(Work+"/unity-motion/queue-complete.json",JsonUtility.ToJson(q,true));
        EditorApplication.Exit(0);
    }
    static void Capture(ShaderJourneyStage stage,Request item)
    {
        var file=Work+"/unity-motion/"+item.mode+".mp4";
        int count=Mathf.CeilToInt(item.duration*60);
        var start=new ProcessStartInfo("ffmpeg.exe","-hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i pipe:0 -an -vf vflip -c:v libx264 -threads 3 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart \""+file+"\""){UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true,RedirectStandardError=true};
        var process=Process.Start(start);var error=process.StandardError.ReadToEndAsync();
        var target=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32);target.Create();
        var image=new Texture2D(1920,1080,TextureFormat.RGB24,false);stage.shotCamera.aspect=1920f/1080f;
        try{
            for(int frame=0;frame<count;frame++){
                stage.Evaluate(frame/60.0);
                var request=new RenderPipeline.StandardRequest{destination=target};
                if(RenderPipeline.SupportsRenderRequest(stage.shotCamera,request))RenderPipeline.SubmitRenderRequest(stage.shotCamera,request);
                else{stage.shotCamera.targetTexture=target;stage.shotCamera.Render();stage.shotCamera.targetTexture=null;}
                var previous=RenderTexture.active;RenderTexture.active=target;image.ReadPixels(new Rect(0,0,1920,1080),0,0);image.Apply();RenderTexture.active=previous;
                var bytes=image.GetRawTextureData();process.StandardInput.BaseStream.Write(bytes,0,bytes.Length);
            }
        }finally{process.StandardInput.Close();process.WaitForExit();target.Release();UnityEngine.Object.DestroyImmediate(image);UnityEngine.Object.DestroyImmediate(target);}
        if(process.ExitCode!=0)throw new InvalidOperationException("Movie encoder failed: "+error.Result);
        File.WriteAllText(Work+"/unity-motion/"+item.mode+".json","{\"mode\":\""+item.mode+"\",\"frames\":"+count+",\"fps\":60,\"nativeWidth\":1920,\"nativeHeight\":1080,\"clock\":\"frame/60\"}");
    }
}
#endif
