Shader "ClaudeShorts/NormalDepth" {
  SubShader {
    Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "ND" Tags { "LightMode"="UniversalForward" }
      Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      struct A { float4 p : POSITION; float3 n : NORMAL; };
      struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; float d : TEXCOORD1; };
      V vert(A i) { V o; float3 w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(w); o.n = TransformObjectToWorldNormal(i.n); o.d = -TransformWorldToView(w).z; return o; }
      half4 frag(V i) : SV_Target { float3 n = normalize(i.n) * 0.5 + 0.5; return half4(n, saturate((i.d - 18.0) / 44.0)); }
      ENDHLSL
    }
  }
}
