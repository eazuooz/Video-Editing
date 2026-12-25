// A dark-on-white picture laid over the scene: the darker the picture, the stronger the tint (episode 154: what the sun sees becomes the shadow).
Shader "ClaudeShorts/Cast" {
  Properties { _MainTex ("Picture", 2D) = "white" {} _Color ("Tint", Color) = (0,0,0,1) }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Cast" Tags { "LightMode"="UniversalForward" }
      Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
      CBUFFER_START(UnityPerMaterial) half4 _Color; float4 _MainTex_ST; CBUFFER_END
      struct A { float4 p : POSITION; float2 u : TEXCOORD0; };
      struct V { float4 p : SV_POSITION; float2 u : TEXCOORD0; };
      V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.u = i.u; return o; }
      half4 frag(V i) : SV_Target { half3 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.u).rgb; return half4(_Color.rgb, _Color.a * saturate(1 - dot(c, 0.3334))); }
      ENDHLSL
    }
  }
}
