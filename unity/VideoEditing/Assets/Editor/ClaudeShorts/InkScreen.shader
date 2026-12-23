Shader "ClaudeShorts/InkScreen" {
  // Full-screen pass of the outline scene: reads the colour, direction and distance pictures and inks a point when its neighbours differ enough.
  // Left and right of _InkSplit.x can show different pictures and different lines, which is how the before/after wipes are made.
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Overlay" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      Cull Off ZTest Always ZWrite Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_InkCol); TEXTURE2D(_InkN); TEXTURE2D(_InkD); SAMPLER(sampler_linear_clamp); SAMPLER(sampler_point_clamp);
      float4 _InkTexel, _InkSplit, _InkEdge, _InkThr, _InkRange, _InkDL, _InkDR, _InkNL, _InkNR;
      struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
      V vert(float4 p : POSITION) { V o; o.p = float4(p.xy, 0.5, 1); o.uv = p.xy * 0.5 + 0.5; if (_InkSplit.w > 0.5) o.uv.y = 1 - o.uv.y; return o; }
      float Dp(float2 uv) { return SAMPLE_TEXTURE2D_LOD(_InkD, sampler_point_clamp, uv, 0).r; }
      float3 Nm(float2 uv) { return SAMPLE_TEXTURE2D_LOD(_InkN, sampler_point_clamp, uv, 0).rgb * 2 - 1; }
      float3 one(float2 uv, float sx) {
        bool left = sx < _InkSplit.x; float view = left ? _InkSplit.y : _InkSplit.z, ed = left ? _InkEdge.x : _InkEdge.y, en = left ? _InkEdge.z : _InkEdge.w;
        float3 base = SAMPLE_TEXTURE2D_LOD(_InkCol, sampler_linear_clamp, uv, 0).rgb;
        if (view > 1.5) { float3 n = Nm(uv) * 0.5 + 0.5; base = n * n; }
        else if (view > 0.5) { float g = 1 - saturate((Dp(uv) - _InkRange.x) / (_InkRange.y - _InkRange.x)); base = lerp(float3(0.012, 0.02, 0.045), float3(0.95, 0.97, 1), g * g); }
        float2 w = _InkTexel.xy * _InkThr.z; float2 a = uv - w, b = uv + w, c = uv + float2(-w.x, w.y), d = uv + float2(w.x, -w.y);
        float da = Dp(a), db = Dp(b), dc = Dp(c), dd = Dp(d);
        float isD = step(_InkThr.x * min(min(da, db), min(dc, dd)), max(abs(da - db), abs(dc - dd)));
        float isN = step(_InkThr.y, max(1 - dot(Nm(a), Nm(b)), 1 - dot(Nm(c), Nm(d))));
        base = lerp(base, (left ? _InkNL : _InkNR).rgb, isN * en);
        base = lerp(base, (left ? _InkDL : _InkDR).rgb, isD * ed);
        return base;
      }
      float4 frag(V i) : SV_Target {
        float2 q = _InkTexel.xy * 0.5; float3 s = one(i.uv + float2(-q.x, -q.y), i.uv.x) + one(i.uv + float2(q.x, -q.y), i.uv.x) + one(i.uv + float2(-q.x, q.y), i.uv.x) + one(i.uv + q, i.uv.x); s *= 0.25;
        if (_InkSplit.x > 0.002 && _InkSplit.x < 0.998) s = lerp(s, float3(1, 1, 1), 1 - smoothstep(0.0015, 0.003, abs(i.uv.x - _InkSplit.x)));
        return float4(s, 1);
      }
      ENDHLSL
    }
  }
}
