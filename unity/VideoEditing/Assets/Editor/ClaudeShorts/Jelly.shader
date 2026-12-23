// A jelly creature on the plane z = 0: round body parts and tapered arm pieces melted together, shaded as if they were thick. _Mode 1 paints only its soft shadow.
Shader "ClaudeShorts/Jelly" {
  Properties { _Mode ("Mode", Float) = 0 _NB ("Body parts", Float) = 0 _NS ("Arm pieces", Float) = 0 _Shift ("Shadow offset", Vector) = (0,0,0,0) _Base ("Base", Color) = (1,0.3,0.45,1) _Dark ("Dark", Color) = (0.6,0.05,0.25,1) _Light ("Light", Color) = (1,0.75,0.75,1) }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Jelly" Tags { "LightMode"="UniversalForward" }
      ZWrite Off Cull Off ZTest LEqual Blend SrcAlpha OneMinusSrcAlpha
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) float _Mode; float _NB; float _NS; float4 _Shift; float4 _Base; float4 _Dark; float4 _Light; CBUFFER_END
      float4 _B[20]; float4 _S[96]; float4 _W[96];
      struct A { float4 p : POSITION; };
      struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); return o; }
      float melt(float a, float b, float k) { float h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * 0.25; }
      float2 field(float2 w) {
        float body = 1e3, arm = 1e3; int nb = (int)_NB, ns = (int)_NS;
        for (int i = 0; i < nb; i++) body = melt(body, length(w - _B[i].xy) - _B[i].z, 0.22);
        for (int j = 0; j < ns; j++) { float2 a = _S[j].xy, d = _S[j].zw - a, q = w - a; float h = saturate(dot(q, d) / max(dot(d, d), 1e-6)); arm = min(arm, length(q - d * h) - lerp(_W[j].x, _W[j].y, h)); }
        return float2(melt(body, arm, 0.18), arm - body);
      }
      float4 frag(V i) : SV_Target {
        float2 w = i.w.xy - _Shift.xy; float2 f = field(w); float d = f.x;
        if (_Mode > 0.5) return float4(0.03, 0.06, 0.16, 0.34 * smoothstep(0.16, -0.12, d));
        float e = max(fwidth(d), 1e-4), a = smoothstep(e, -e, d); clip(a - 0.004);
        float x = 0.012; float2 g = float2(field(w + float2(x, 0)).x - field(w - float2(x, 0)).x, field(w + float2(0, x)).x - field(w - float2(0, x)).x) / (2 * x); g /= max(length(g), 1e-4);
        float thick = lerp(0.075, 0.26, smoothstep(-0.05, 0.15, f.y)), t = saturate(-d / thick), z = sqrt(saturate(1 - (1 - t) * (1 - t)));
        float3 n = normalize(float3(g * (1 - t), z + 0.02)), l = normalize(float3(-0.45, 0.75, 0.55));
        float dif = saturate(dot(n, l)), spec = pow(saturate(dot(n, normalize(l + float3(0, 0, 1)))), 60), rim = pow(1 - n.z, 2.2);
        float3 c = lerp(_Dark.rgb, _Base.rgb, saturate(0.25 + 0.95 * dif)); c = lerp(c, _Light.rgb, 0.38 * smoothstep(0.72, 1, dif)); c += 0.16 * rim * saturate(-n.y + 0.2) * _Light.rgb; c = lerp(c, float3(1, 1, 1), 0.85 * smoothstep(0.35, 0.8, spec));
        c = lerp(_Dark.rgb * 0.55, c, smoothstep(0, 0.035, -d));
        return float4(c, a);
      }
      ENDHLSL
    }
  }
}
