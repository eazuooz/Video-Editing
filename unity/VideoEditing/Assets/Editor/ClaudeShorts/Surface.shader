// 10905: one shader for every wall, pillar and floor of three corridors that have the same shape. The material is worked out from the place in the world, so nothing but _Kind differs:
// 0 bare grey block, 1 wooden boards, 2 rough stone blocks, 3 rusty iron plates. It has arrived everywhere left of _Front. _Claw adds scratches on top of the same boards.
Shader "ClaudeShorts/Surface" {
  Properties { _Kind ("Kind", Float) = 0 _Front ("Front", Float) = 99 _Claw ("Claw", Float) = 0 _Base ("Floor height", Float) = 0 _ClawAt ("Claw place", Vector) = (0,0,0,0) }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Surface" Tags { "LightMode"="UniversalForward" }
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex vert
      #pragma fragment frag
      #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
      #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
      CBUFFER_START(UnityPerMaterial) float4 _ClawAt; float _Kind, _Front, _Claw, _Base; CBUFFER_END
      struct A { float4 p : POSITION; float3 n : NORMAL; };
      struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; };
      struct Skin { float3 c; float h; float g; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); return o; }
      float h21(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
      float vn(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h21(i), h21(i + float2(1, 0)), f.x), lerp(h21(i + float2(0, 1)), h21(i + 1), f.x), f.y); }
      float fbm(float2 p) { return vn(p) * 0.52 + vn(p * 2.03 + 7.1) * 0.27 + vn(p * 4.1 + 3.3) * 0.14 + vn(p * 8.3 + 1.7) * 0.07; }
      float3 C(float r, float g, float b) { return pow(float3(r, g, b) / 255.0, 2.2); }
      Skin clay(float2 u) { Skin m; float2 a = abs(frac(u / 0.685) - 0.5); a = (0.5 - a) * 0.685; float l = 1 - smoothstep(0.008, 0.022, min(a.x, a.y)); m.c = lerp(C(222, 226, 234), C(164, 173, 190), l); m.h = 0; m.g = 0.05; return m; }
      Skin wood(float2 u) {
        Skin m; float rh = 0.4567, L = 2.6, r = floor(u.y / rh), fy = frac(u.y / rh), x = u.x / L + h21(float2(r + 0.5, 3.7)) * 5, ci = floor(x), fx = frac(x), id = h21(float2(r * 1.7 + 0.3, ci * 2.3 + 1.1));
        float dy = min(fy, 1 - fy) * rh, dx = min(fx, 1 - fx) * L, d = min(dx, dy), warp = vn(float2(u.x * 0.9 + id * 31, u.y * 3.1)), ring = 0.5 + 0.5 * sin(u.y * 34 + warp * 11 + id * 20), fib = vn(float2(u.x * 3 + id * 11, u.y * 58));
        m.c = lerp(lerp(C(232, 170, 100), C(205, 136, 76), id), C(156, 94, 48), 0.30 * ring * ring + 0.20 * fib) * lerp(0.25, 1, smoothstep(0.004, 0.024, d));
        float nail = 1 - smoothstep(0.017, 0.028, length(float2(dx - 0.11, (fy < 0.5 ? fy - 0.26 : fy - 0.74) * rh))); m.c = lerp(m.c, C(72, 58, 52), nail); m.h = 0.020 * smoothstep(0, 0.05, d) + 0.0022 * ring; m.g = 0.16; return m;
      }
      float J(float n, float r) { return 0.34 * (h21(float2(n + 0.5, r + 7.5)) - 0.5); }
      Skin stone(float2 u) {
        Skin m; float2 v = u + 0.06 * (float2(vn(u * 3.7), vn(u * 3.7 + 9)) - 0.5); float rh = 0.548, W = 1.02, r = floor(v.y / rh), fy = frac(v.y / rh), x = v.x / W + h21(float2(r + 0.5, 1.3)) * 4, i = floor(x), b0 = i + J(i, r), b1 = i + 1 + J(i + 1, r), lo, hi, id;
        if (x < b0) { lo = i - 1 + J(i - 1, r); hi = b0; id = i - 1; } else if (x >= b1) { lo = b1; hi = i + 2 + J(i + 2, r); id = i + 1; } else { lo = b0; hi = b1; id = i; }
        float dx = min(x - lo, hi - x) * W, dy = min(fy, 1 - fy) * rh, rr = 0.12, d = min(min(dx, dy), rr - length(max(rr - float2(dx, dy), 0)));
        float k = h21(float2(id * 3.1 + 0.7, r * 5.3 + 2.9)), n1 = fbm(u * 3.1 + k * 9), n2 = fbm(u * 12); float3 a = lerp(C(166, 174, 190), C(120, 128, 146), k); a = lerp(a, C(176, 162, 146), step(0.76, frac(k * 7.7)) * 0.75);
        m.c = a * (0.62 + 0.75 * n1) * (0.80 + 0.4 * n2); m.c = lerp(C(48, 50, 60), m.c, smoothstep(0.012, 0.036, d)); float moss = smoothstep(0.62, 0.76, fbm(u * 1.5 + 4.2) + 0.15 * (1 - saturate(d / 0.12)) + 0.10 * n2); m.c = lerp(m.c, C(104, 150, 70) * (0.55 + 0.9 * n2), moss * 0.85);
        m.h = 0.055 * smoothstep(0, 0.11, d) + 0.034 * n1 + 0.012 * n2; m.g = 0.10; return m;
      }
      Skin iron(float2 u) {
        Skin m; float2 S = float2(1.66, 1.37), x = u / S; x.x += 0.5 * fmod(abs(floor(x.y)), 2); float2 i = floor(x), p = (x - i) * S, e = min(p, S - p); float d = min(e.x, e.y), id = h21(i + 2.3), sx = S.x / 6, sy = S.y / 5;
        float rd = min(length(float2(p.x - (floor(p.x / sx) + 0.5) * sx, e.y - 0.11)), length(float2(e.x - 0.11, p.y - (floor(p.y / sy) + 0.5) * sy))), riv = 1 - smoothstep(0.036, 0.048, rd);
        float n1 = fbm(u * 2.1 + id * 13), n2 = fbm(u * 11 + 3), st = vn(float2(u.x * 11 + id * 5, u.y * 1.1 + id * 3)), rust = smoothstep(0.48, 0.80, 0.72 * n1 + 0.30 * st * saturate(1.25 - p.y / S.y) + 0.26 * (1 - saturate(d / 0.24)) + 0.20 * n2);
        float3 steel = lerp(C(112, 128, 146), C(84, 98, 116), id) * (0.85 + 0.3 * n2), ru = lerp(lerp(C(126, 58, 30), C(208, 112, 48), saturate(n2 * 1.8 - 0.25)), C(78, 38, 28), 0.55 * st * st);
        m.c = lerp(steel, ru, rust) * lerp(0.26, 1, smoothstep(0.004, 0.022, d)); m.c = lerp(m.c, lerp(C(160, 174, 188), C(180, 98, 48), rust * 0.8), riv * 0.8);
        m.h = 0.030 * smoothstep(0, 0.036, d) + 0.036 * sqrt(saturate(1 - rd / 0.048)) + 0.010 * rust * n2; m.g = lerp(0.62, 0.06, rust); return m;
      }
      Skin pick(float k, float2 u) { if (k < 0.5) return clay(u); if (k < 1.5) return wood(u); if (k < 2.5) return stone(u); return iron(u); }
      float2 claw(float2 u) {
        float2 best = 0; for (int i = 0; i < 4; i++) {
          float2 a = _ClawAt.xy + float2(-1.05 + 0.56 * i, 0.84 + 0.10 * sin(i * 2.1)), b = a + float2(0.62, -1.62 - 0.18 * sin(i * 1.3 + 1)), ab = b - a; float t = saturate(dot(u - a, ab) / dot(ab, ab)); float2 c = a + ab * t + float2(-0.15 * sin(t * 3.14159), 0);
          float w = 0.095 * pow(saturate(sin(t * 3.14159)), 0.6) * step(t, _Claw), d = length(u - c) + 0.03 * (vn(u * 24) - 0.5); if (w > 0.004) { best.x = max(best.x, 1 - smoothstep(w - 0.018, w, d)); best.y = max(best.y, 1 - smoothstep(w + 0.010, w + 0.050, d)); } }
        return best;
      }
      half4 frag(V i) : SV_Target {
        float3 n = normalize(i.n), an = abs(n), w = i.w, T = float3(1, 0, 0), B = float3(0, 1, 0); w.y -= _Base; float2 u = w.xy; bool wall = an.z >= an.x && an.z >= an.y;
        if (!wall && an.y >= an.x) { u = w.xz + float2(0, 5.2); B = float3(0, 0, 1); } else if (!wall) { u = w.zy; T = float3(0, 0, 1); }
        float K = i.w.x < _Front ? _Kind : 0, e = 0.007; Skin m = pick(K, u); float hx = pick(K, u + float2(e, 0)).h, hy = pick(K, u + float2(0, e)).h, h0 = m.h;
        if (_Claw > 0.001 && wall && i.w.z > 1.3) { float2 s = claw(u), sx = claw(u + float2(e, 0)), sy = claw(u + float2(0, e)); m.c = lerp(m.c, C(250, 214, 158), s.y * 0.75); m.c = lerp(m.c, C(58, 28, 16), s.x); h0 -= 0.05 * s.x; hx -= 0.05 * sx.x; hy -= 0.05 * sy.x; }
        float3 N = normalize(n - (T * (hx - h0) + B * (hy - h0)) / e * 0.75);
        Light l = GetMainLight(TransformWorldToShadowCoord(i.w)); float ndl = saturate(dot(N, l.direction)); float3 v = normalize(_WorldSpaceCameraPos - i.w); float spec = pow(saturate(dot(N, normalize(l.direction + v))), lerp(8, 50, m.g)) * m.g * 0.5;
        float lamp = 0; for (int k = 0; k < 4; k++) { float2 q = float2(w.x - (-6.3 + 4.2 * k), w.y - 1.8); lamp += exp(-dot(q, q) * 1.0); }
        float ao = wall ? lerp(0.70, 1, smoothstep(0, 0.5, w.y)) * lerp(0.72, 1, smoothstep(2.74, 2.1, w.y)) : 1;
        float3 col = m.c * (SampleSH(N) * ao + l.color * ndl * l.shadowAttenuation + float3(1.0, 0.70, 0.36) * lamp * 0.42) + spec * l.color * l.shadowAttenuation;
        if (abs(_Front) < 6.9) col += exp(-pow((i.w.x - _Front) * 4.5, 2)) * float3(1.0, 0.80, 0.30) * 0.9;
        return half4(col, 1);
      }
      ENDHLSL
    }
    UsePass "Universal Render Pipeline/Lit/ShadowCaster"
  }
}
