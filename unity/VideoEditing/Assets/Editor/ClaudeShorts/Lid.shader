// The lid of episode 193. It paints no colour at all. It marks its pixels in the stencil buffer and, with _ZW 1, also leaves its distance in the depth buffer.
Shader "ClaudeShorts/Lid" {
  Properties { _ZW ("Write depth", Float) = 1 _ZT ("Depth test, 4 nearer only, 8 always", Float) = 4 }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry+450" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Lid" Tags { "LightMode"="UniversalForward" }
      ColorMask 0 ZWrite [_ZW] ZTest [_ZT] Cull Off
      Stencil { Ref 1 WriteMask 1 Comp Always Pass Replace }
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) float _ZW, _ZT; CBUFFER_END
      float4 vert(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
      half4 frag() : SV_Target { return 0; }
      ENDHLSL
    }
  }
}
