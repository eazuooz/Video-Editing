// Sea for episode 193: one waving sheet. It keeps every wave; the lid (Lid.shader) only decides which pixels of it are painted.
// _Comp 8 paints everywhere, 6 skips every pixel the lid touched (wrong when a wave is in front). With a depth-writing lid, _Comp 8 plus the normal depth test is right.
Shader "ClaudeShorts/Sea" {
  Properties { _Wave ("Direction x,z, wave number, height", Vector) = (1,0,1.2,0.16) _Bump ("Big wave x,z,height", Vector) = (0,0,0,0) _T ("Time", Float) = 0 _Grid ("Cloth lines", Float) = 0 _Size ("Sheet half size", Vector) = (32,32,0,0) _Cut ("Cut at z", Float) = -99 _Ghost ("Dashed inside the boat", Float) = 0 _Storm ("Storm", Float) = 0 _Sky ("Sky", Color) = (0.6,0.85,0.95,1) _Alpha ("Alpha", Float) = 0.93 _Comp ("Stencil compare", Float) = 8 }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry+480" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Sea" Tags { "LightMode"="UniversalForward" }
      Blend SrcAlpha OneMinusSrcAlpha ZWrite On ZTest LEqual Cull Off
      Stencil { Ref 1 ReadMask 1 Comp [_Comp] }
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex vert
      #pragma fragment frag
      #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
      CBUFFER_START(UnityPerMaterial) float4 _Wave, _Bump, _Size, _Sky; float4x4 _W2B; float _T, _Grid, _Cut, _Ghost, _Storm, _Alpha, _Comp; CBUFFER_END
      struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; };
      float H(float2 p) { float2 d = _Wave.xy, e = normalize(d + 0.6 * float2(-d.y, d.x)); float2 b = (p - _Bump.xy) / float2(3.4, 0.95); return _Wave.w * (sin(_Wave.z * dot(d, p) - 1.9 * _T) + 0.35 * sin(1.9 * _Wave.z * dot(e, p) - 2.7 * _T + 1.3)) + _Bump.z * exp(-dot(b, b)); }
      float hash(float2 p) { return frac(sin(dot(p, float2(41.3, 289.1))) * 43758.5); }
      float noise(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(hash(i), hash(i + float2(1, 0)), f.x), lerp(hash(i + float2(0, 1)), hash(i + 1), f.x), f.y); }
      float hull(float x) { return x > -0.2 ? 1.12 * sqrt(max(0.0015, 1 - pow(saturate((x + 0.2) / 2.85), 2.4))) : 1.12 - 0.22 * pow((x + 0.2) / 2.1, 2); }
      V vert(float4 p : POSITION) { V o; o.w = TransformObjectToWorld(p.xyz); o.w.y += H(o.w.xz); o.p = TransformWorldToHClip(o.w); return o; }
      half4 frag(V i) : SV_Target {
        float2 q = i.w.xz; clip(_Size.xy - abs(q)); clip(i.w.z - _Cut);
        float2 e = float2(0.05, 0); float3 n = normalize(float3(H(q - e.xy) - H(q + e.xy), 0.1, H(q - e.yx) - H(q + e.yx))); n = normalize(n + 0.10 * float3(noise(q * 3 + _T) - 0.5, 0, noise(q * 3 - _T + 7) - 0.5));
        float3 v = normalize(_WorldSpaceCameraPos - i.w), l = normalize(_MainLightPosition.xyz); float top = saturate(i.w.y / (_Wave.w * 1.35 + 0.02 + _Bump.z * 0.8) * 0.5 + 0.5);
        float3 c = lerp(float3(0.008, 0.135, 0.33), float3(0.035, 0.50, 0.66), top); c = lerp(c, lerp(float3(0.006, 0.060, 0.13), float3(0.03, 0.30, 0.36), top), _Storm);
        c *= 0.62 + 0.55 * saturate(dot(n, l)); c += float3(0.30, 0.55, 0.60) * pow(1 - saturate(dot(n, v)), 3) * 0.45; c += pow(saturate(dot(n, normalize(l + v))), 90) * 0.9;
        float fm = noise(q * lerp(2.6, 3.6, _Storm) + float2(_T * 0.5, 0)) * 0.6 + noise(q * 6.1 - _T * 0.4) * 0.4; float foam = smoothstep(0.80, 0.98, top + (fm - 0.5) * lerp(0.55, 1.1, _Storm)) * lerp(0.85, 0.62, _Storm);
        float3 b = mul(_W2B, float4(i.w, 1)).xyz; float hw = hull(b.x), edge = max(abs(b.z) - hw, max(b.x - 2.62, -2.34 - b.x)); foam = max(foam, smoothstep(0.30, 0.05, edge + fm * 0.16) * step(0, edge) * step(abs(b.y), 1.1)); c = lerp(c, float3(0.93, 0.98, 1), foam);
        c *= lerp(0.55, 1, GetMainLight(TransformWorldToShadowCoord(i.w)).shadowAttenuation);
        float2 g = abs(frac(q) - 0.5); c = lerp(c, float3(1, 1, 1), smoothstep(0.465, 0.485, max(g.x, g.y)) * _Grid); float hem = min(_Size.x - abs(q.x), _Size.y - abs(q.y)); c = lerp(c, float3(1, 1, 1), step(hem, 0.14));
        c = lerp(c, _Sky.rgb, smoothstep(16, 32, distance(i.w, _WorldSpaceCameraPos)) * step(20, _Size.x)); float a = _Alpha;
        if (_Cut > -50) { float lip = smoothstep(0.10, 0.05, i.w.z - _Cut); c = lerp(c, float3(0.85, 0.97, 1), lip); }
        if (_Ghost > 0.5 && edge < -0.05) { float dash = step(0.42, frac(q.x * 2.4)), rim = step(i.w.z - _Cut, 0.13); clip(dash - 0.5); c = lerp(float3(0.70, 0.93, 1), float3(1, 0.80, 0.12), rim); a = lerp(0.30, 1, rim); }
        return half4(c, a);
      }
      ENDHLSL
    }
  }
}
