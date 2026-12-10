using System;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.RenderGraphModule.Util;

// Copies the real camera depth while its render-graph resource is still alive.
public sealed class ShaderJourneyDepthFeature : ScriptableRendererFeature
{
    public static RenderTexture Output;
    public static bool Copied;
    DepthPass pass;
    public override void Create(){pass=new DepthPass{renderPassEvent=RenderPassEvent.AfterRenderingTransparents};}
    public override void AddRenderPasses(ScriptableRenderer renderer,ref RenderingData data)
    {
        if(Output==null||data.cameraData.camera.name!="ShotCamera_FHD60")return;
        pass.ConfigureInput(ScriptableRenderPassInput.Depth);renderer.EnqueuePass(pass);
    }
    protected override void Dispose(bool disposing){pass?.Dispose();}
    sealed class DepthPass:ScriptableRenderPass
    {
        Material material;RTHandle handle;RenderTexture last;
        public override void RecordRenderGraph(RenderGraph graph,ContextContainer frameData)
        {
            var resources=frameData.Get<UniversalResourceData>();
            if(!resources.cameraDepthTexture.IsValid())throw new InvalidOperationException("URP camera depth was not allocated for the capture pass.");
            if(!material)material=CoreUtils.CreateEngineMaterial("Hidden/Yamyam/ShaderJourney/NativeDepth");
            if(last!=Output){handle?.Release();handle=RTHandles.Alloc(Output);last=Output;}
            var target=graph.ImportTexture(handle);
            var parameters=new RenderGraphUtils.BlitMaterialParameters(resources.cameraDepthTexture,target,material,0);
            graph.AddBlitPass(parameters,passName:"Yamyam Capture Actual Camera Depth");
            Copied=true;
        }
        public void Dispose(){handle?.Release();CoreUtils.Destroy(material);}
    }
}
