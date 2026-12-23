Shader "ClaudeShorts/InkObj" {
  // One shader for every object of the outline scene. _InkMode picks what is written: 0 colour (deliberately flat shading), 1 the direction the surface faces, 2 the distance from the camera in metres.
  Properties { _Color ("Color", Color) = (1,1,1,1) }
  SubShader {
    Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) float4 _Color; CBUFFER_END
      float _InkMode, _InkFlat; float3 _InkSun;
      struct A { float4 p : POSITION; float3 n : NORMAL; };
      struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; float d : TEXCOORD1; };
      V vert(A i) { V o; float3 w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(w); o.n = TransformObjectToWorldNormal(i.n); o.d = -TransformWorldToView(w).z; return o; }
      float4 frag(V i) : SV_Target {
        float3 n = normalize(i.n);
        if (_InkMode > 1.5) return float4(i.d, i.d, i.d, 1);
        if (_InkMode > 0.5) return float4(n * 0.5 + 0.5, 1);
        float l = saturate(dot(n, normalize(_InkSun))); return float4(_Color.rgb * (1 - _InkFlat + _InkFlat * l), 1);
      }
      ENDHLSL
    }
  }
}
