Shader "ClaudeShorts/Smear" {
  // Shows a rendered picture on a flat panel. Mode 0: as it is. Mode 1: blurred along each point's own movement, nearer things over farther ones.
  // Mode 2: blurred as if everything, the car too, stood still on the road. Left and right of _Split may use different modes.
  Properties { _Col ("Col", 2D) = "black" {} _Vel ("Vel", 2D) = "black" {} _VelW ("VelW", 2D) = "black" {} _Set ("split, left, right, amount", Vector) = (0,0,0,1) _Size ("Size", Vector) = (984,908,0,0) }
  SubShader {
    Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_Col); TEXTURE2D(_Vel); TEXTURE2D(_VelW); SAMPLER(sampler_linear_clamp); SAMPLER(sampler_point_clamp);
      float4 _Set, _Size;
      struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
      V vert(float4 v : POSITION, float2 uv : TEXCOORD0) { V o; o.p = TransformObjectToHClip(v.xyz); o.uv = uv; return o; }
      float3 C(float2 uv) { return SAMPLE_TEXTURE2D_LOD(_Col, sampler_linear_clamp, uv, 0).rgb; }
      float3 M(float2 uv) { float3 v = SAMPLE_TEXTURE2D_LOD(_Vel, sampler_point_clamp, uv, 0).rgb; v.xy *= _Set.w; return v; }
      #define N 48
      float3 own(float2 uv) {
        float3 me = M(uv), c0 = C(uv); float2 px = _Size.xy, vm = me.xy; float best = length(vm * px); bool moving = best > 1.5;
        static const float R[6] = { 6, 16, 32, 54, 82, 116 };
        for (int r = 0; r < 6; r++) for (int k = 0; k < 12; k++) {
          float a = (k + 0.5 * (r & 1)) * 0.5235988; float2 o = float2(cos(a), sin(a)) * R[r]; float3 n = M(uv + o / px); float2 q = n.xy * px; float l = length(q); if (l <= best) continue;
          float side = abs(o.x * q.y - o.y * q.x) / l; if (R[r] <= 0.5 * l + 3 && side < 0.27 * R[r] + 2 && (moving || n.z < me.z + 0.6)) { best = l; vm = n.xy; }
        }
        if (best < 0.75) return c0;
        float3 acc = 0; for (int i = 0; i < N; i++) {
          float t = (i + 0.5) / N - 0.5; float2 p = uv + vm * t; float3 s = M(p); float d = abs(t) * best, w = saturate(0.5 * length(s.xy * px) - d + 1.5); if (!moving && s.z > me.z + 0.6) w = 0; acc += lerp(c0, C(p), w);
        }
        return acc / N;
      }
      float3 whole(float2 uv) { float2 v = SAMPLE_TEXTURE2D_LOD(_VelW, sampler_point_clamp, uv, 0).rg * _Set.w; float3 acc = 0; for (int i = 0; i < N; i++) acc += C(uv + v * ((i + 0.5) / N - 0.5)); return acc / N; }
      float4 frag(V i) : SV_Target {
        float m = i.uv.x < _Set.x ? _Set.y : _Set.z; float3 c = m > 1.5 ? whole(i.uv) : m > 0.5 ? own(i.uv) : C(i.uv);
        if (_Set.x > 0.002 && _Set.x < 0.998) c = lerp(c, float3(1, 1, 1), 1 - smoothstep(0.002, 0.0035, abs(i.uv.x - _Set.x)));
        return float4(c, 1);
      }
      ENDHLSL
    }
  }
}
