Shader "Hidden/Yamyam/ShaderJourney/NativeDepth"
{
 SubShader { Tags { "RenderPipeline"="UniversalPipeline" } ZTest Always ZWrite Off Cull Off
  Pass { HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
   float4 Frag(Varyings i):SV_Target {
    float raw=SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_PointClamp,i.texcoord,0).r;
    float d=LinearEyeDepth(raw,_ZBufferParams)/55.0;
    return float4(d,d,d,1);
   }
   ENDHLSL
  }
 }
}
