// Sky and ground computed per pixel. _Mode 0: a fixed sky gradient and a flat ground plane (how a skybox behaves).
// _Mode 1: single-scattering Rayleigh atmosphere marched along the view ray around a spherical planet.
// Model planet: radius 600 km, atmosphere 70 km, scale height 8 km (deliberately small so curvature shows early).
Shader "ClaudeShorts/Atmo" {
  Properties { _Alt ("Altitude km", Float) = 1 _Pitch ("Pitch rad", Float) = -0.17 _Mode ("Mode", Float) = 1 _Aspect ("Aspect", Float) = 1.8 _Tan ("TanHalfFov", Float) = 0.577 }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Atmo" Tags { "LightMode"="UniversalForward" }
      ZWrite Off Cull Off ZTest Always
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) float _Alt; float _Pitch; float _Mode; float _Aspect; float _Tan; CBUFFER_END
      struct A { float4 p : POSITION; float2 uv : TEXCOORD0; };
      struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
      V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.uv = i.uv; return o; }
      static const float RP = 600.0, RA = 670.0, HS = 8.0, SUNI = 22.0;
      static const float3 BETA = float3(5.8e-3, 13.5e-3, 33.1e-3);
      static const float3 SUN = float3(0.5494, 0.4995, 0.6693);
      float hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
      float noise(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(hash(i), hash(i + float2(1, 0)), f.x), lerp(hash(i + float2(0, 1)), hash(i + float2(1, 1)), f.x), f.y); }
      float3 ground(float2 q, float dist) {
        float n = 0, a = 0, s = 260.0;
        for (int k = 0; k < 9; k++) { float amp = exp2(-0.6 * k), keep = saturate(2.0 - dist / (s * 30.0)); n += lerp(0.5, noise(q / s + k * 7.31), keep) * amp; a += amp; s *= 0.42; }
        n /= a; float d = 0, b = 0; s = 40.0;
        for (int j = 0; j < 6; j++) { float amp = exp2(-0.5 * j), keep = saturate(2.0 - dist / (s * 30.0)); d += lerp(0.5, noise(q / s + 31.7 + j * 3.1), keep) * amp; b += amp; s *= 0.4; }
        d /= b; float3 land = lerp(float3(0.16, 0.36, 0.13), float3(0.46, 0.42, 0.24), smoothstep(0.35, 0.65, d)), sea = lerp(float3(0.03, 0.12, 0.30), float3(0.05, 0.20, 0.40), d);
        return lerp(sea, land, smoothstep(0.49, 0.51, n));
      }
      bool sphere(float3 o, float3 d, float r, out float t0, out float t1) { float b = dot(o, d), c = dot(o, o) - r * r, h = b * b - c; t0 = 0; t1 = 0; if (h < 0) return false; h = sqrt(h); t0 = -b - h; t1 = -b + h; return true; }
      float3 scatter(float3 o, float3 d, float tmax, out float3 trans) {
        float t0, t1; trans = 1; if (!sphere(o, d, RA, t0, t1) || t1 <= 0) return 0; t0 = max(t0, 0); t1 = min(t1, tmax); if (t1 <= t0) return 0;
        const int N = 32; float ds = (t1 - t0) / N, od = 0; float3 sum = 0;
        for (int i = 0; i < N; i++) {
          float3 p = o + d * (t0 + (i + 0.5) * ds); float dens = exp(-max(length(p) - RP, 0) / HS) * ds; od += dens;
          float s0, s1, p0, p1; sphere(p, SUN, RA, s0, s1); bool blocked = sphere(p, SUN, RP, p0, p1) && p1 > 0;
          if (!blocked) { const int M = 8; float dl = s1 / M, ol = 0; for (int j = 0; j < M; j++) { float3 q = p + SUN * ((j + 0.5) * dl); ol += exp(-max(length(q) - RP, 0) / HS) * dl; } sum += exp(-BETA * (od + ol)) * dens; }
        }
        trans = exp(-BETA * od); float mu = dot(d, SUN); return SUNI * BETA * (3.0 / (16.0 * 3.14159265)) * (1 + mu * mu) * sum;
      }
      half4 frag(V i) : SV_Target {
        float sp = sin(_Pitch), cp = cos(_Pitch); float3 fwd = float3(0, sp, cp), up = float3(0, cp, -sp);
        float3 d = normalize(fwd + float3(1, 0, 0) * ((i.uv.x - 0.5) * 2 * _Aspect * _Tan) + up * ((i.uv.y - 0.5) * 2 * _Tan)); float3 col;
        if (_Mode < 0.5) {
          float3 sky = lerp(float3(0.55, 0.72, 0.93), float3(0.12, 0.33, 0.78), pow(saturate(d.y), 0.55));
          if (d.y < -1e-4) { float t = _Alt / -d.y; float3 g = ground(d.xz * t, t) * (0.25 + 0.75 * SUN.y) * 1.5; col = lerp(g, float3(0.55, 0.72, 0.93), 1 - exp(-t / 260.0)); } else col = sky;
          return half4(col, 1);
        }
        float3 o = float3(0, RP + _Alt, 0); float t0, t1; float3 trans;
        if (sphere(o, d, RP, t0, t1) && t0 > 0) { float3 P = o + d * t0, n = normalize(P); float3 g = ground(P.xz, t0) * (SUNI / 3.14159265) * (0.06 + 0.94 * saturate(dot(n, SUN))); float3 ins = scatter(o, d, t0, trans); col = g * trans + ins; }
        else col = scatter(o, d, 1e9, trans);
        col = 1 - exp(-col * 1.5); return half4(col, 1);
      }
      ENDHLSL
    }
  }
}
