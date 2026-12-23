// Lawn for episode 183. One small picture (_Mask) says where the grass was cut; every blade looks up its own root position in it.
// _Mode 0: blades, 1: the picture itself on a board, 2: the ground below the blades, 3: snow that sinks where the picture is white.
Shader "ClaudeShorts/Mow" {
  Properties { _Mask ("Cut map", 2D) = "black" {} _Mode ("Mode", Float) = 0 _Lawn ("Lawn size", Vector) = (7,5,0,0) _Long ("Long", Float) = 0.42 _Short ("Short", Float) = 0.08 _T ("Time", Float) = 0 }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Mow" Tags { "LightMode"="UniversalForward" }
      ZWrite On Cull Off
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex vert
      #pragma fragment frag
      #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
      TEXTURE2D(_Mask); SAMPLER(sampler_Mask);
      CBUFFER_START(UnityPerMaterial) float4 _Mask_ST, _Lawn; float _Mode, _Long, _Short, _T; CBUFFER_END
      struct A { float4 p : POSITION; float2 root : TEXCOORD0; float2 rnd : TEXCOORD1; };
      struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float4 d : TEXCOORD1; };
      float cut(float2 r) { return SAMPLE_TEXTURE2D_LOD(_Mask, sampler_Mask, r / _Lawn.xy + 0.5, 0).r; }
      V vert(A i) {
        V o; float3 q = i.p.xyz; o.d = float4(i.root, i.p.y, i.rnd.x);
        if (_Mode < 0.5) { float m = cut(i.root), h = lerp(_Long, _Short, m) * (0.78 + 0.44 * i.rnd.x), b = i.p.y * i.p.y * h; float2 dir = float2(cos(i.rnd.y), sin(i.rnd.y)); q.xz += dir * b * 0.36 + float2(0.24, 0.08) * b * sin(_T * 2.1 + i.root.x * 1.4 + i.root.y * 0.8); q.y = i.p.y * h; }
        o.w = TransformObjectToWorld(q); o.p = TransformWorldToHClip(o.w); return o;
      }
      half4 frag(V i) : SV_Target {
        float m = cut(i.d.xy);
        if (_Mode > 0.5 && _Mode < 1.5) { float2 g = abs(frac(i.d.xy * 2) - 0.5); float grid = smoothstep(0.47, 0.5, max(g.x, g.y)); float3 c = lerp(float3(0.018, 0.026, 0.050), float3(1, 1, 1), smoothstep(0.35, 0.65, m)); return half4(lerp(c, float3(0.16, 0.20, 0.30), grid * 0.35), 1); }
        if (_Mode > 2.5) { float2 e = float2(0.035, 0); float3 n = normalize(float3(cut(i.d.xy + e.xy) - cut(i.d.xy - e.xy), 0.55, cut(i.d.xy + e.yx) - cut(i.d.xy - e.yx))); float lit = saturate(dot(n, normalize(_MainLightPosition.xyz))), sd = GetMainLight(TransformWorldToShadowCoord(i.w)).shadowAttenuation; float3 c = lerp(float3(0.70, 0.80, 0.92), float3(0.26, 0.42, 0.66), saturate(m) * 0.75); return half4(c * (0.42 + 0.85 * lit) * lerp(0.62, 1, sd), 1); }
        float s = saturate(m), y = _Mode < 0.5 ? i.d.z : 0; float3 lng = lerp(float3(0.030, 0.130, 0.030), float3(0.20, 0.46, 0.075), y), sht = lerp(float3(0.27, 0.47, 0.10), float3(0.74, 0.90, 0.34), y);
        float3 c = lerp(lng, sht, s) * (0.86 + 0.28 * i.d.w); if (_Mode > 1.5) c = lerp(float3(0.045, 0.15, 0.035), float3(0.42, 0.62, 0.17), s);
        float sh = GetMainLight(TransformWorldToShadowCoord(i.w)).shadowAttenuation; return half4(c * lerp(0.52, 1.05, sh), 1);
      }
      ENDHLSL
    }
  }
}
