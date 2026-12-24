Shader "ClaudeShorts/SmearVel" {
  // Writes how far each visible point moved on screen since the earlier picture (rg, in screen fractions) and its distance (b).
  Properties { _D0 ("D0", Vector) = (1,0,0,0) _D1 ("D1", Vector) = (0,1,0,0) _D2 ("D2", Vector) = (0,0,1,0) }
  SubShader {
    Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      float4x4 _SmCur, _SmPrev;
      CBUFFER_START(UnityPerMaterial) float4 _D0, _D1, _D2; CBUFFER_END
      struct V { float4 p : SV_POSITION; float4 c : TEXCOORD0; float4 q : TEXCOORD1; float d : TEXCOORD2; };
      V vert(float4 v : POSITION) { V o; float4 w = float4(TransformObjectToWorld(v.xyz), 1); o.p = TransformWorldToHClip(w.xyz); o.c = mul(_SmCur, w); o.q = mul(_SmPrev, float4(dot(_D0, w), dot(_D1, w), dot(_D2, w), 1)); o.d = -TransformWorldToView(w.xyz).z; return o; }
      float4 frag(V i) : SV_Target { float2 a = i.c.xy / i.c.w, b = i.q.xy / max(i.q.w, 0.05); return float4((a - b) * 0.5, i.d, 1); }
      ENDHLSL
    }
  }
}
