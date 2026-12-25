// One finished picture used as a surface: whole, cut into glass pieces, or read a little off along a sword line (episode 176).
Shader "ClaudeShorts/Shard" {
  Properties { _MainTex ("Picture", 2D) = "white" {} _Aspect ("Width / height", Float) = 1 _White ("White", Float) = 0
    _L0 ("Cut 0: normal.xy, distance, shift", Vector) = (0,1,0,0) _L1 ("Cut 1", Vector) = (0,1,0,0) _L2 ("Cut 2", Vector) = (0,1,0,0) _G ("Line glow per cut", Vector) = (0,0,0,0) }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Shard" Tags { "LightMode"="UniversalForward" }
      ZWrite On Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
      CBUFFER_START(UnityPerMaterial) float4 _MainTex_ST; float _Aspect, _White; float4 _L0, _L1, _L2, _G; CBUFFER_END
      struct A { float4 p : POSITION; float3 n : NORMAL; float2 u : TEXCOORD0; };
      struct V { float4 p : SV_POSITION; float2 u : TEXCOORD0; float3 n : TEXCOORD1; };
      V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.u = i.u; o.n = TransformObjectToWorldNormal(i.n); return o; }
      float2 slide(float2 q, float4 l) { float s = dot(q, l.xy) - l.z; return float2(-l.y, l.x) * (s > 0 ? 1 : -1) * l.w * exp(-abs(s) * 2.2); }
      float ridge(float2 q, float4 l, float g) { return g * exp(-abs(dot(q, l.xy) - l.z) * 90); }
      float3 pic(float2 u) { return SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, u).rgb; }
      half4 frag(V i, bool front : SV_IsFrontFace) : SV_Target {
        float2 q = (i.u * 2 - 1) * float2(_Aspect, 1); float2 off = (slide(q, _L0) + slide(q, _L1) + slide(q, _L2)) * 0.5 / float2(_Aspect, 1);
        float3 c = float3(pic(i.u + off).r, pic(i.u + off * 1.10).g, pic(i.u + off * 1.20).b);
        float3 n = normalize(i.n); float tilt = 1 - abs(n.z); // the untouched picture faces along z
        float hot = pow(saturate(dot(n, normalize(float3(0.25, 0.55, -0.80)))), 40) * saturate(tilt * 14);
        c = c * (1 - 0.35 * saturate(tilt * 1.6)) + hot * 0.55;
        c += ridge(q, _L0, _G.x) + ridge(q, _L1, _G.y) + ridge(q, _L2, _G.z);
        c = lerp(c, 1, _White);
        return half4(c, 1);
      }
      ENDHLSL
    }
  }
}
