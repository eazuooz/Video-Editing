// Metaballs: every ball adds a brightness that fades to zero at distance _R; the sum is shown as light (_Mode 0) or painted only where it passes _T (_Mode 1).
Shader "ClaudeShorts/Goo" {
  Properties { _Mode ("Mode", Float) = 1 _Count ("Count", Float) = 0 _R ("Reach", Float) = 0.2 _T ("Threshold", Float) = 0.7 _Alpha ("Alpha", Float) = 1 _Band ("Rim width", Float) = 1.75 _Cut ("Left edge", Float) = -1000 _Deep ("Deep", Color) = (0.1,0.45,0.9,1) _Rim ("Rim", Color) = (0.8,0.95,1,1) }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Goo" Tags { "LightMode"="UniversalForward" }
      ZWrite Off Cull Off ZTest LEqual Blend SrcAlpha OneMinusSrcAlpha
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) float _Mode; float _Count; float _R; float _T; float _Alpha; float _Cut; float _Band; float4 _Deep; float4 _Rim; CBUFFER_END
      float4 _Pts[320];
      struct A { float4 p : POSITION; };
      struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); return o; }
      float4 frag(V i) : SV_Target {
        float3 c = _WorldSpaceCameraPos; float2 w = c.xy + (i.w.xy - c.xy) * (c.z / (c.z - i.w.z)); // read the plane z = 0 where the balls are
        clip(w.x - _Cut); float f = 0; int n = (int)_Count;
        for (int k = 0; k < n; k++) { float2 d = w - _Pts[k].xy; float q = dot(d, d) / (_R * _R); if (q < 1) f += (1 - q) * (1 - q); }
        if (_Mode < 0.5) return float4(lerp(_Deep.rgb, _Rim.rgb, saturate(f * 0.72)), saturate(f * 0.95) * _Alpha);
        float e = max(fwidth(f), 1e-4), a = smoothstep(_T - e, _T + e, f), b = smoothstep(_T, _T * _Band, f);
        return float4(lerp(_Rim.rgb, _Deep.rgb, b), a * _Alpha);
      }
      ENDHLSL
    }
  }
}
