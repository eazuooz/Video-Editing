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
        ConfigurePipeline();
        ShaderJourneyBuilder.BuildAll();
        SampleExisting();
    }
    public static void SampleExisting()
    {
        ConfigurePipeline();
        Directory.CreateDirectory(Work+"/unity-review-v2");
        index=0;EditorApplication.delayCall+=Next;
    }
    public static void ConfigurePipeline()
    {
        var renderer=AssetDatabase.LoadAssetAtPath<ScriptableObject>("Assets/Settings/PC_Renderer.asset");
        var serialized=new SerializedObject(renderer);
        serialized.FindProperty("m_RendererFeatures").ClearArray();
        var priming=serialized.FindProperty("m_DepthPrimingMode");if(priming!=null)priming.intValue=0;
        serialized.ApplyModifiedPropertiesWithoutUndo();EditorUtility.SetDirty(renderer);AssetDatabase.SaveAssets();
        const string featurePath="Assets/ShaderJourney/NativeDepthFeature.asset";
        var feature=AssetDatabase.LoadAssetAtPath<ShaderJourneyDepthFeature>(featurePath);
        if(!feature){feature=ScriptableObject.CreateInstance<ShaderJourneyDepthFeature>();AssetDatabase.CreateAsset(feature,featurePath);}
        var features=serialized.FindProperty("m_RendererFeatures");features.InsertArrayElementAtIndex(0);features.GetArrayElementAtIndex(0).objectReferenceValue=feature;
        serialized.ApplyModifiedPropertiesWithoutUndo();EditorUtility.SetDirty(renderer);AssetDatabase.SaveAssets();
        var pipeline=AssetDatabase.LoadAssetAtPath<RenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset");
        if(!pipeline)throw new InvalidOperationException("URP pipeline did not load");
        GraphicsSettings.defaultRenderPipeline=pipeline;QualitySettings.renderPipeline=pipeline;
    }
    static void Next()
    {
        try{
            if(index>=modes.Length){
                foreach(var name in new[]{"Yamyam/ShaderJourney/Surface","Yamyam/ShaderJourney/Water","Yamyam/ShaderJourney/Interior","Hidden/Yamyam/ShaderJourney/Post","Hidden/Yamyam/ShaderJourney/NativeDepth"}){
                    var shader=Shader.Find(name);if(!shader)throw new InvalidOperationException("Missing shader: "+name);
                    var messages=ShaderUtil.GetShaderMessages(shader);File.WriteAllText(Work+"/unity-review-v2/"+name.Split('/').Last()+"-shader-messages.txt",string.Join("\n",messages.Select(e=>e.severity+": "+e.message)));
                    if(messages.Any(e=>e.severity==UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error))throw new InvalidOperationException("Shader compiler errors: "+name);
                }
                if(File.Exists(Work+"/unity-review-v2/failure.txt"))File.Move(Work+"/unity-review-v2/failure.txt",Work+"/unity-review-v2/prior-failure-"+DateTime.UtcNow.ToString("yyyyMMddHHmmss")+".txt");
                File.WriteAllText(Work+"/unity-review-v2/sample-complete.json","{\"complete\":true,\"samples\":"+modes.Length+",\"renderWidth\":1920,\"renderHeight\":1080,\"fullVideoCapture\":false}");
                EditorApplication.Exit(0);return;
            }
            var mode=modes[index++];
            EditorSceneManager.OpenScene("Assets/VideoScenes/ShaderJourney/"+mode+"/Stage.unity");
            var stage=UnityEngine.Object.FindAnyObjectByType<ShaderJourneyStage>();
            stage.Evaluate(mode=="water_render"?1.3:1.1);
            Capture(stage.shotCamera,Work+"/unity-review-v2/"+mode+".png");
            if(mode=="water_render"){
                foreach(int frame in new[]{0,1,2,30,60}){stage.Evaluate(frame/60.0);ExportWater(stage,frame);Capture(stage.shotCamera,Work+"/unity-review-v2/water-frame-"+frame.ToString("000")+".png");}
            }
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
        var original=new RenderTexture(1920,1080,24);var a=new RenderTexture(1920,1080,0);var b=new RenderTexture(1920,1080,0);var depth=new RenderTexture(1920,1080,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);
        foreach(var rt in new[]{original,a,b,depth})rt.Create();
        ShaderJourneyDepthFeature.Output=depth;ShaderJourneyDepthFeature.Copied=false;
        Render(stage.shotCamera,original);
        ShaderJourneyDepthFeature.Output=null;
        if(!ShaderJourneyDepthFeature.Copied)throw new InvalidOperationException("Native camera depth copy pass did not run; no substitute depth is allowed.");
        var post=new Material(Shader.Find("Hidden/Yamyam/ShaderJourney/Post"));
        Save(depth,Work+"/unity-review-v2/postprocess-linear-depth.png");
        File.WriteAllText(Work+"/unity-review-v2/depth-readback.json","{\"source\":\"UniversalResourceData.cameraDepthTexture\",\"capturePass\":\"AfterRenderingTransparents render-graph copy to persistent RT\",\"width\":1920,\"height\":1080,\"conversion\":\"LinearEyeDepth / 55\",\"sameColorCameraAndFrame\":true}");
        post.SetFloat("_Mode",0);Graphics.Blit(original,a,post);Save(a,Work+"/unity-review-v2/bloom-bright-pass.png");
        post.SetFloat("_Mode",1);
        for(int i=0;i<12;i++){post.SetVector("_Direction",new Vector4(3,0,0,0));Graphics.Blit(a,b,post);post.SetVector("_Direction",new Vector4(0,3,0,0));Graphics.Blit(b,a,post);}
        Save(a,Work+"/unity-review-v2/bloom-blur.png");post.SetFloat("_Mode",2);post.SetTexture("_Source",original);Graphics.Blit(a,b,post);Save(b,Work+"/unity-review-v2/bloom-combined.png");
        Graphics.Blit(original,a);post.SetFloat("_Mode",1);
        for(int i=0;i<8;i++){post.SetVector("_Direction",new Vector4(4,0,0,0));Graphics.Blit(a,b,post);post.SetVector("_Direction",new Vector4(0,4,0,0));Graphics.Blit(b,a,post);}
        float focus=-stage.shotCamera.worldToCameraMatrix.MultiplyPoint(stage.actor.transform.position+Vector3.up).z/55;
        post.SetFloat("_Mode",3);post.SetFloat("_Focus",focus);post.SetTexture("_DepthTex",depth);Graphics.Blit(a,b,post);Save(b,Work+"/unity-review-v2/depth-of-field.png");
        foreach(var rt in new[]{original,a,b,depth}){rt.Release();UnityEngine.Object.DestroyImmediate(rt);}UnityEngine.Object.DestroyImmediate(post);
    }
    [Serializable]class HeightSample{public int frame,gridSize,windowX,windowY,windowSize;public float seconds;public float[] heights;public string source;}
    static void ExportWater(ShaderJourneyStage stage,int frame)
    {
        var input=stage.CurrentHeight;if(!input)throw new InvalidOperationException("Actual GPU height texture missing");
        var previous=RenderTexture.active;RenderTexture.active=input;
        var texture=new Texture2D(input.width,input.height,TextureFormat.RFloat,false,true);texture.ReadPixels(new Rect(0,0,input.width,input.height),0,0);texture.Apply();RenderTexture.active=previous;
        var pixels=texture.GetPixels();var values=new float[49];int start=input.width/2-3;
        for(int y=0;y<7;y++)for(int x=0;x<7;x++)values[y*7+x]=pixels[(start+y)*input.width+start+x].r;
        var report=new HeightSample{frame=frame,seconds=frame/60f,gridSize=input.width,windowX=start,windowY=start,windowSize=7,heights=values,source="ReadPixels of current RFloat GPU compute result; same texture bound to the water vertex and pixel shaders"};
        File.WriteAllText(Work+"/unity-review-v2/water-frame-"+frame.ToString("000")+".json",JsonUtility.ToJson(report,true));UnityEngine.Object.DestroyImmediate(texture);
    }
}
#endif
