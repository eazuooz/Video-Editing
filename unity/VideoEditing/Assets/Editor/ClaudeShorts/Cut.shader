// Opaque surface that is skipped inside one circle on the screen (episode 161): the house in front of a hidden character.
Shader "ClaudeShorts/Cut" {
  Properties { _Color ("Color", Color) = (1,1,1,1) }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Cut" Tags { "LightMode"="UniversalForward" }
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) half4 _Color; CBUFFER_END
      float4 _CutHole; // centre x and y in target pixels, radius in pixels
      float4 _CutSun;  // direction towards the light
      struct A { float4 p : POSITION; float3 n : NORMAL; };
      struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; };
      V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); return o; }
      half4 frag(V i) : SV_Target {
        clip(length(i.p.xy - _CutHole.xy) - _CutHole.z);
        half d = saturate(dot(normalize(i.n), _CutSun.xyz));
        return half4(_Color.rgb * (0.52 + 0.5 * d) * _CutSun.w, 1);
      }
      ENDHLSL
    }
  }
}
