#if UNITY_EDITOR
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Yamyam.ShaderJourney;

public static class ShaderJourneyCapture
{
    const string Work="D:/YamyamProduction/reference-video-20261210/analysis-v1";
    static string[] modes=ShaderJourneyBuilder.Modes;
    static int index=0;
    public static void BuildAndSample()
    {
        var pipeline=AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset");
        if(!pipeline)throw new InvalidOperationException("URP pipeline did not load");
        GraphicsSettings.defaultRenderPipeline=pipeline;QualitySettings.renderPipeline=pipeline;
        ShaderJourneyBuilder.BuildAll();
        Directory.CreateDirectory(Work+"/unity-review-v2");
        index=0;EditorApplication.delayCall+=Next;
    }
    static void Next()
    {
        try{
            if(index>=modes.Length){
                File.WriteAllText(Work+"/unity-review-v2/sample-complete.json","{\"complete\":true,\"samples\":"+modes.Length+",\"renderWidth\":1920,\"renderHeight\":1080,\"fullVideoCapture\":false}");
                EditorApplication.Exit(0);return;
            }
            var mode=modes[index++];
            EditorSceneManager.OpenScene("Assets/VideoScenes/ShaderJourney/"+mode+"/Stage.unity");
            var stage=UnityEngine.Object.FindAnyObjectByType<ShaderJourneyStage>();
            stage.Evaluate(mode=="water_render"?1.3:1.1);
            Capture(stage.shotCamera,Work+"/unity-review-v2/"+mode+".png");
            if(mode=="postprocess")PostSamples(stage);
            if(mode=="uv"){
                var texture=stage.skin.sharedMaterial.GetTexture("_BaseMap");
                if(texture){var atlas=new RenderTexture(texture.width,texture.height,0);atlas.Create();Graphics.Blit(texture,atlas);Save(atlas,Work+"/unity-review-v2/actual-character-atlas.png");atlas.Release();UnityEngine.Object.DestroyImmediate(atlas);}
            }
            stage.ExportSelection(Work+"/unity-review-v2/"+mode+"-selection.json");
            var errors=ShaderUtil.GetShaderMessages(Shader.Find("Yamyam/ShaderJourney/Surface"));
            File.WriteAllText(Work+"/unity-review-v2/surface-shader-messages.txt",string.Join("\n",errors.Select(e=>e.severity+": "+e.message)));
            errors=ShaderUtil.GetShaderMessages(Shader.Find("Yamyam/ShaderJourney/Water"));
            File.WriteAllText(Work+"/unity-review-v2/water-shader-messages.txt",string.Join("\n",errors.Select(e=>e.severity+": "+e.message)));
            EditorApplication.delayCall+=Next;
        }catch(Exception ex){Debug.LogException(ex);File.WriteAllText(Work+"/unity-review-v2/failure.txt",ex.ToString());EditorApplication.Exit(1);}
    }
    public static void Capture(Camera camera,string path)
    {
        var target=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32){antiAliasing=1};target.Create();
        Render(camera,target);Save(target,path);target.Release();UnityEngine.Object.DestroyImmediate(target);
    }
    public static void Render(Camera camera,RenderTexture target)
    {
        camera.aspect=1920f/1080f;
        var request=new RenderPipeline.StandardRequest{destination=target};
        if(RenderPipeline.SupportsRenderRequest(camera,request))RenderPipeline.SubmitRenderRequest(camera,request);
        else{camera.targetTexture=target;camera.Render();camera.targetTexture=null;}
    }
    public static void Save(RenderTexture target,string path)
    {
        var previous=RenderTexture.active;RenderTexture.active=target;
        var image=new Texture2D(target.width,target.height,TextureFormat.RGB24,false);image.ReadPixels(new Rect(0,0,target.width,target.height),0,0);image.Apply();
        File.WriteAllBytes(path,image.EncodeToPNG());RenderTexture.active=previous;
        UnityEngine.Object.DestroyImmediate(image);
    }
    static void PostSamples(ShaderJourneyStage stage)
    {
        var original=new RenderTexture(1920,1080,24);var a=new RenderTexture(1920,1080,0);var b=new RenderTexture(1920,1080,0);var depth=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);
        foreach(var rt in new[]{original,a,b,depth})rt.Create();
        Render(stage.shotCamera,original);
        var post=new Material(Shader.Find("Hidden/Yamyam/ShaderJourney/Post"));post.SetFloat("_Mode",0);Graphics.Blit(original,a,post);Save(a,Work+"/unity-review-v2/bloom-bright-pass.png");
        post.SetFloat("_Mode",1);
        for(int i=0;i<12;i++){post.SetVector("_Direction",new Vector4(3,0,0,0));Graphics.Blit(a,b,post);post.SetVector("_Direction",new Vector4(0,3,0,0));Graphics.Blit(b,a,post);}
        Save(a,Work+"/unity-review-v2/bloom-blur.png");post.SetFloat("_Mode",2);post.SetTexture("_Source",original);Graphics.Blit(a,b,post);Save(b,Work+"/unity-review-v2/bloom-combined.png");
        foreach(var mat in stage.surfaceMaterials){mat.SetFloat("_Mode",4);mat.SetFloat("_DepthMax",55);}
        Render(stage.shotCamera,depth);Save(depth,Work+"/unity-review-v2/postprocess-linear-depth.png");
        foreach(var mat in stage.surfaceMaterials)mat.SetFloat("_Mode",0);
        Graphics.Blit(original,a);post.SetFloat("_Mode",1);
        for(int i=0;i<8;i++){post.SetVector("_Direction",new Vector4(4,0,0,0));Graphics.Blit(a,b,post);post.SetVector("_Direction",new Vector4(0,4,0,0));Graphics.Blit(b,a,post);}
        float focus=-stage.shotCamera.worldToCameraMatrix.MultiplyPoint(stage.actor.transform.position+Vector3.up).z/55;
        post.SetFloat("_Mode",3);post.SetFloat("_Focus",focus);post.SetTexture("_DepthTex",depth);Graphics.Blit(a,b,post);Save(b,Work+"/unity-review-v2/depth-of-field.png");
        foreach(var rt in new[]{original,a,b,depth}){rt.Release();UnityEngine.Object.DestroyImmediate(rt);}UnityEngine.Object.DestroyImmediate(post);
    }
}
#endif
