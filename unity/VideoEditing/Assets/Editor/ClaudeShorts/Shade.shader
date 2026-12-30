// The true shadow of an object on one flat surface, thrown by one small lamp (episode 10603): every point of the mesh is carried along the ray from the lamp to the plane.
// _Plane = (normal, d) with the normal pointing to the lamp's side. The stencil keeps overlapping parts from darkening twice.
Shader "ClaudeShorts/Shade" {
  Properties { _Color ("Tint", Color) = (0.3,0.3,0.5,1) _Lamp ("Lamp", Vector) = (0,1,0,0) _Plane ("Plane", Vector) = (0,1,0,0) _Ref ("Stencil", Float) = 1 }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Shade" Tags { "LightMode"="UniversalForward" }
      Blend DstColor Zero ZWrite Off Cull Off ZTest LEqual Offset -1, -1
      Stencil { Ref [_Ref] Comp NotEqual Pass Replace }
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) half4 _Color; float4 _Lamp; float4 _Plane; float _Ref; CBUFFER_END
      struct A { float4 p : POSITION; };
      struct V { float4 p : SV_POSITION; float c : SV_ClipDistance0; };
      V vert(A i) {
        V o; float3 w = TransformObjectToWorld(i.p.xyz);
        float dl = dot(_Plane.xyz, _Lamp.xyz) + _Plane.w, dp = dot(_Plane.xyz, w) + _Plane.w;
        o.p = mul(UNITY_MATRIX_VP, float4(dl * w - dp * _Lamp.xyz, dl - dp)); o.c = dl - dp - 0.01; return o;
      }
      half4 frag(V i) : SV_Target { return half4(_Color.rgb, 1); }
      ENDHLSL
    }
  }
}
