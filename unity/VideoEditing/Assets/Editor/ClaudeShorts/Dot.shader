// Small round droplets for episode 182: each quad is cut to a soft circle.
Shader "ClaudeShorts/Dot" {
  Properties { _Color ("Color", Color) = (1,1,1,1) }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent+10" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Dot" Tags { "LightMode"="UniversalForward" }
      Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) half4 _Color; CBUFFER_END
      struct A { float4 p : POSITION; float2 u : TEXCOORD0; };
      struct V { float4 p : SV_POSITION; float2 u : TEXCOORD0; };
      V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.u = i.u; return o; }
      half4 frag(V i) : SV_Target { float r = length(i.u * 2 - 1); return half4(_Color.rgb, _Color.a * (1 - smoothstep(0.65, 1.0, r))); }
      ENDHLSL
    }
  }
}
