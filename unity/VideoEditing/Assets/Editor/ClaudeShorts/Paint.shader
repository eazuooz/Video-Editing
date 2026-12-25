// A picture painted in code, shown without lighting and with its own transparency (used with Brush.cs).
Shader "ClaudeShorts/Paint" {
  Properties { _MainTex ("Picture", 2D) = "white" {} _Color ("Tint", Color) = (1,1,1,1) [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest ("ZTest", Float) = 4 }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Paint" Tags { "LightMode"="UniversalForward" }
      Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off ZTest [_ZTest]
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
      CBUFFER_START(UnityPerMaterial) half4 _Color; float4 _MainTex_ST; float _ZTest; CBUFFER_END
      struct A { float4 p : POSITION; float2 u : TEXCOORD0; };
      struct V { float4 p : SV_POSITION; float2 u : TEXCOORD0; };
      V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.u = i.u * _MainTex_ST.xy + _MainTex_ST.zw; return o; }
      half4 frag(V i) : SV_Target { return SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.u) * _Color; }
      ENDHLSL
    }
  }
}
