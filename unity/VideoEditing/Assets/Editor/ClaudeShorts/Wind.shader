Shader "ClaudeShorts/Wind" {
  // Grass, leaves and flags that all read one wind: two pictures of soft blotches sliding over the ground. Kind 0 grass, 1 leaves, 2 flag, 3 the blotch picture itself.
  Properties { _Fade ("Fade", Float) = 1 }
  SubShader {
    Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_WNoise); SAMPLER(sampler_linear_repeat);
      float4 _WDir, _WOff, _WAmp, _WSky; float _WCut, _WHi; // dir.xy, own sway, fixed push | offset of big and small blotches | big, small, time, always | haze colour, amount
      struct A { float4 p : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; float4 r : TEXCOORD1; float2 kind : TEXCOORD2; };
      struct V { float4 p : SV_POSITION; float3 c : COLOR; float3 q : TEXCOORD0; float2 kind : TEXCOORD1; };
      float big(float2 p) { return smoothstep(0.44, 0.74, SAMPLE_TEXTURE2D_LOD(_WNoise, sampler_linear_repeat, (p - _WOff.xy) / 44, 0).r); }
      float wind(float2 p) { return _WAmp.w + _WAmp.x * big(p) + _WAmp.y * (SAMPLE_TEXTURE2D_LOD(_WNoise, sampler_linear_repeat, (p - _WOff.zw) / 9 + 0.37, 0).r - 0.5) * 2; }
      V vert(A v) {
        V o; float2 root = v.r.xy, dir = _WDir.xy, perp = float2(-dir.y, dir.x); float T = _WAmp.z, rnd = v.r.w; float3 P = v.p.xyz, c = v.c.rgb; float b = _WDir.w >= 0 ? _WDir.w : wind(root);
        if (v.kind.x < 0.5) {
          float L = root.x < _WCut ? 0 : v.r.z, k = v.uv.y, a = rnd * 6.2832; float2 push = dir * (b + 0.05 * sin(T * 6 + rnd * 60) * (_WDir.w < 0)) + float2(cos(rnd * 91), sin(rnd * 91)) * 0.16 * (_WDir.w < 0);
          if (_WDir.z > 0.5) push = float2(cos(rnd * 57), sin(rnd * 57)) * (0.15 + 0.75 * sin(T * (2.6 + 4.2 * frac(rnd * 13)) + rnd * 80));
          float m = max(length(push), 0.001), th = min(m, 1.38); float2 d = push / m; float2 off = d * L * (1 - cos(th * k)) / th; P = float3(root.x + off.x, L * sin(th * k) / th, root.y + off.y); P.xz += float2(cos(a), sin(a)) * v.uv.x * (root.x >= _WCut);
          float lie = saturate(_WDir.z > 0.5 ? m * 0.55 : (b - 0.12) * 1.05); c = lerp(c * float3(0.30, 0.36, 0.34), c, pow(k, 0.75)) + float3(0.52, 0.47, 0.27) * _WHi * lie * k * k;
        } else if (v.kind.x < 1.5) {
          float h = saturate(P.y / 5); P.xz += dir * b * h * h * 0.95 + perp * sin(T * 11 + rnd * 70) * 0.05 * b; P.y += sin(T * 9 + rnd * 40) * 0.05 * b - b * b * h * 0.12; c *= 0.72 + 0.42 * saturate(dot(normalize(v.n), normalize(float3(-0.35, 0.8, -0.5))));
        } else if (v.kind.x < 2.5) {
          float s = v.uv.x, w = s * 6.5 - T * 9; float drop = lerp(1.15, 0.10, saturate(b * 1.5)); P = float3(root.x, v.r.z, root.y); P.xz += dir * v.kind.y * s * cos(drop) + perp * sin(w) * 0.17 * s; P.y += v.uv.y - v.kind.y * s * sin(drop); c *= 0.86 + 0.16 * cos(w);
        }
        if (v.kind.x > 0.5 && v.kind.x < 1.5) P += float3(root.x, 0, root.y); float3 W = TransformObjectToWorld(P); o.p = TransformWorldToHClip(W); float dist = length(W - _WorldSpaceCameraPos); o.c = v.kind.x > 2.5 ? c : lerp(c, _WSky.rgb, smoothstep(14, 62, dist) * _WSky.w); o.q = float3(W.xz, v.uv.x); o.kind = float2(v.kind.x, v.uv.y); return o;
      }
      float4 frag(V i) : SV_Target {
        if (i.kind.x > 2.5) { float g = big(i.q.xy); return float4(lerp(float3(0.10, 0.20, 0.42), float3(0.98, 0.99, 1.0), g), 1); }
        return float4(i.c, 1);
      }
      ENDHLSL
    }
  }
}
