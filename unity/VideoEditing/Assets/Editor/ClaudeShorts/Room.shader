// Toy room for episode 173. Every point counts how much of the surrounding light reaches it.
// _Mode 0: no shade. 1: rays against the whole room. 2: only what the camera picture knows (depth seen from the camera).
Shader "ClaudeShorts/Room" {
  Properties { _Color ("Colour", Color) = (1,1,1,1) _Pat ("Pattern", Float) = 0 _Glow ("Glow", Float) = 0 }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Room" Tags { "LightMode"="UniversalForward" }
      ZWrite On Cull Back
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) float4 _Color; float _Pat, _Glow; CBUFFER_END
      float4 _BC[56], _BH[56], _SP[20]; int _BN, _SN; float _Radius, _Power; float4 _Split; // x: border, y: mode left, z: mode right, w: fade
      float4 _Look; // x: view left of border, y: view right of border (0 picture, 1 depth, 2 shade only)
      float4 _Cam; float4x4 _VP; float4 _Tile; // columns, rows, finished squares, on
      struct A { float4 p : POSITION; float3 n : NORMAL; };
      struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); return o; }
      float h21(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
      float vn(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h21(i), h21(i + float2(1, 0)), f.x), lerp(h21(i + float2(0, 1)), h21(i + 1), f.x), f.y); }
      float cast(float3 o, float3 d, float tmax) {
        float best = tmax;
        for (int i = 0; i < _BN; i++) {
          float3 p = o - _BC[i].xyz, q = d; float c = _BH[i].w, s = _BC[i].w; p.xz = float2(c * p.x - s * p.z, s * p.x + c * p.z); q.xz = float2(c * q.x - s * q.z, s * q.x + c * q.z);
          float3 iv = 1 / (abs(q) < 1e-5 ? 1e-5 : q), a = -p * iv, b = _BH[i].xyz * abs(iv); float3 lo = a - b, hi = a + b; float t0 = max(lo.x, max(lo.y, lo.z)), t1 = min(hi.x, min(hi.y, hi.z)); if (t1 > max(t0, 0) && t0 < best) best = max(t0, 0);
        }
        for (int j = 0; j < _SN; j++) { float3 p = o - _SP[j].xyz; float b = dot(p, d), e = dot(p, p) - _SP[j].w * _SP[j].w, h = b * b - e; if (h > 0) { float t = -b - sqrt(h); if (t < best && t > 0) best = t; else if (e < 0) best = 0; } }
        return best;
      }
      void basis(float3 n, out float3 t, out float3 b) { float s = n.z >= 0 ? 1 : -1, a = -1 / (s + n.z), c = n.x * n.y * a; t = float3(1 + s * n.x * n.x * a, s * c, -s * n.x); b = float3(c, s + n.y * n.y * a, -n.y); }
      float ign(float2 p) { return frac(52.9829189 * frac(dot(p, float2(0.06711056, 0.00583715)))); }
      float rays(float3 w, float3 n, float2 px) {
        float3 t, b; basis(n, t, b); float rot = ign(px) * 6.2831853, sum = 0; const int N = 56;
        for (int k = 0; k < N; k++) { float u = (k + 0.5) / N, r = sqrt(u), a = k * 2.3999632 + rot; float3 d = t * (r * cos(a)) + b * (r * sin(a)) + n * sqrt(1 - u); float h = cast(w + n * 0.004, d, _Radius); float q = h / _Radius; sum += 1 - q * q; }
        return 1 - sum / N;
      }
      float screen(float3 w, float3 n, float2 px) {
        float3 t, b; basis(n, t, b); float rot = ign(px) * 6.2831853, sum = 0; const int N = 40;
        for (int k = 0; k < N; k++) {
          float u = frac((k + 0.5) * 0.7548777), r = sqrt(u), a = k * 2.3999632 + rot, q = (k + 0.5) / N, len = _Radius * lerp(0.06, 1, q * q); float3 s = w + n * 0.01 + (t * (r * cos(a)) + b * (r * sin(a)) + n * sqrt(1 - u)) * len;
          float4 c = mul(_VP, float4(s, 1)); float2 v = c.xy / c.w; if (abs(v.x) > 1 || abs(v.y) > 1) continue; // outside the picture: nothing is known there
          float3 d = s - _Cam.xyz; float L = length(d), h = cast(_Cam.xyz, d / L, L + 0.5); if (h < L - 0.012) sum += smoothstep(0, 1, _Radius / max(L - h, 1e-3)) * (1 - 0.55 * len / _Radius) * 1.45;
        }
        return saturate(1 - sum / N);
      }
      float shade(float m, float3 w, float3 n, float2 px) { float a = m < 0.5 ? 1 : m < 1.5 ? rays(w, n, px) : screen(w, n, px); return pow(saturate(a), _Power); }
      half4 frag(V i) : SV_Target {
        float3 n = normalize(i.n), w = i.w; float3 base = _Color.rgb;
        if (_Pat > 0.5 && _Pat < 1.5) { float r = floor(w.x / 0.30), y = w.z / 1.5 + 0.37 * r, g = step(frac(w.x / 0.30), 0.03) + step(frac(y), 0.008); base *= (0.88 + 0.16 * h21(float2(r, floor(y))) + 0.07 * vn(float2(w.x * 30, w.z * 3))) * (1 - 0.28 * saturate(g)); }
        else if (_Pat > 1.5 && _Pat < 2.5) { float u = abs(n.x) > 0.5 ? w.z : w.x; base *= step(frac(u / 0.44), 0.5) > 0.5 ? 1.0 : 0.95; float2 q = float2(frac(u / 0.44) - 0.25, frac(w.y / 0.44 + 0.5 * step(0.5, frac(u / 0.88))) - 0.5) * 0.44; base = lerp(base, float3(1, 0.96, 0.84), 0.55 * smoothstep(0.034, 0.028, length(q))); }
        else if (_Pat > 2.5 && _Pat < 3.5) { base *= 0.93 + 0.12 * vn(float2(w.x * 4 + w.z * 4, w.y * 26)); }
        else if (_Pat > 3.5) { float2 q = float2((w.x - 0.1) / 1.2, (w.z + 0.25) / 0.85); float e = max(abs(q.x), abs(q.y)); base = e > 0.88 ? float3(1, 0.95, 0.82) : e > 0.78 ? base * 0.86 : frac((q.x * 1.2 + q.y * 0.85) * 2.2) < 0.5 ? base : base * 1.10; }
        float2 uv = i.p.xy / _ScreenParams.xy; bool R = uv.x > _Split.x; float mode = R ? _Split.z : _Split.y, look = R ? _Look.y : _Look.x; float mark = 0;
        if (_Tile.w > 0.5) { float2 g = float2(uv.x, _ProjectionParams.x > 0 ? uv.y : 1 - uv.y) * _Tile.xy, c = floor(g), e = abs(frac(g) - 0.5); float id = c.y * _Tile.x + c.x; mode = id < _Tile.z ? 1 : 0; float now = abs(id - floor(_Tile.z)) < 0.5 ? 1 : 0; mark = now * (max(e.x, e.y) > 0.42 ? 1 : 0.35); }
        float ao = shade(mode, w, n, i.p.xy); float lit = 0.80 + 0.17 * n.y + 0.07 * n.x - 0.05 * n.z; float3 warm = float3(1.0, 0.975, 0.93);
        float3 col = base * lit * warm; float3 dark = lerp(float3(0.09, 0.06, 0.12), base * 0.36, 0.50); col = lerp(dark * lit, col, ao); col += _Color.rgb * _Glow;
        if (look > 0.5 && look < 1.5) { float d = length(w - _Cam.xyz); float g = saturate(1.06 - (d - 3.0) / 5.2); col = g.xxx * float3(0.92, 0.97, 1); } else if (look > 1.5) col = ao.xxx;
        col = lerp(col, float3(1, 0.86, 0.25), mark); return half4(saturate(col), 1);
      }
      ENDHLSL
    }
  }
}
