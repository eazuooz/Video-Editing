Shader "ClaudeShorts/Retro" {
  // 169: shows up to three captured pictures as handheld screens. A small picture is read without smoothing, so every square of its grid stays visible,
  // and each screen has its own colour limit: 0 none, 1 four shades of brightness, 2 thirty-two steps per colour channel (32,768 colours).
  // Screen 0 can be wiped between two limits and magnified around a point, with the grid of squares drawn in.
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Overlay" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      Cull Off ZTest Always ZWrite Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_R0); TEXTURE2D(_R1); TEXTURE2D(_R2); SAMPLER(sampler_linear_clamp); SAMPLER(sampler_point_clamp);
      // rect: x, y, width, height in stage pixels, y down. size: picture width, height, limit left of the wipe, limit right of it.
      // wipe: x wipe position 0..1 on screen 0, y magnification, zw centre of the magnified view. misc: x flip the stage, y grid strength, z flip the pictures.
      float4 _RRect0, _RRect1, _RRect2, _RSize0, _RSize1, _RSize2, _RWipe, _RMisc, _RBack, _RBezel;
      struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
      V vert(float4 p : POSITION) { V o; o.p = float4(p.xy, 0.5, 1); o.uv = p.xy * 0.5 + 0.5; if (_RMisc.x > 0.5) o.uv.y = 1 - o.uv.y; return o; }
      float3 ToS(float3 c) { return pow(max(c, 0), 1 / 2.2); }
      float3 ToL(float3 c) { return pow(max(c, 0), 2.2); }
      float3 Limit(float3 lin, float mode) {
        float3 s = ToS(lin);
        if (mode > 1.5) return ToL(floor(s * 31 + 0.5) / 31);
        if (mode > 0.5) {
          float l = dot(s, float3(0.3, 0.59, 0.11)); float k = min(floor(l * 4), 3);
          float3 a = float3(0.06, 0.22, 0.06), b = float3(0.19, 0.38, 0.19), c = float3(0.48, 0.62, 0.12), d = float3(0.74, 0.84, 0.38);
          return ToL(k < 0.5 ? a : k < 1.5 ? b : k < 2.5 ? c : d);
        }
        return lin;
      }
      float3 Pic(Texture2D t, float4 size, float2 uv) {
        float2 st = _RMisc.z > 0.5 ? uv : float2(uv.x, 1 - uv.y);
        if (size.x > 700) return t.SampleLevel(sampler_linear_clamp, st, 0).rgb;
        return t.SampleLevel(sampler_point_clamp, (floor(st * size.xy) + 0.5) / size.xy, 0).rgb;
      }
      void Screen(Texture2D t, float4 rect, float4 size, float2 p, int k, inout float3 col) {
        if (rect.z < 1) return;
        float2 q = (p - rect.xy) / rect.zw; float2 e = (abs(q - 0.5) - 0.5) * rect.zw; float m = max(e.x, e.y);
        if (m > 12) return;
        if (m > 0) { col = _RBezel.rgb; return; }
        float2 uv = q; float zoom = 1;
        if (k == 0) { zoom = _RWipe.y; uv = _RWipe.zw + (q - 0.5) / zoom; }
        float3 c = Pic(t, size, uv); float mode = (k == 0 && q.x > _RWipe.x) ? size.w : size.z; c = Limit(c, mode);
        if (k == 0 && _RMisc.y > 0) {
          float cell = rect.z / size.x * zoom; float2 g = abs(frac(uv * size.xy) - 0.5) * cell;
          float ln = step(cell * 0.5 - 1.0, max(g.x, g.y)); c = lerp(c, c * 0.45, ln * _RMisc.y * saturate((cell - 10) / 10));
        }
        col = c;
      }
      float4 frag(V i) : SV_Target {
        float2 p = float2(i.uv.x * 984, (1 - i.uv.y) * 908); float3 col = _RBack.rgb;
        Screen(_R2, _RRect2, _RSize2, p, 2, col); Screen(_R1, _RRect1, _RSize1, p, 1, col); Screen(_R0, _RRect0, _RSize0, p, 0, col);
        return float4(col, 1);
      }
      ENDHLSL
    }
  }
}
