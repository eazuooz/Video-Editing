Shader "ClaudeShorts/Flat" {
  Properties { _Color ("Color", Color) = (1,1,1,1) [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest ("ZTest", Float) = 4 }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Flat" Tags { "LightMode"="UniversalForward" }
      Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off ZTest [_ZTest]
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) half4 _Color; float _ZTest; CBUFFER_END
      struct A { float4 p : POSITION; half4 c : COLOR; };
      struct V { float4 p : SV_POSITION; half4 c : COLOR; };
      V vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.c = i.c; return o; }
      half4 frag(V i) : SV_Target { return _Color; }
      ENDHLSL
    }
  }
}
