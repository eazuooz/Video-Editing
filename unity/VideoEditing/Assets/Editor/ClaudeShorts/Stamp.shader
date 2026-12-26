Shader "ClaudeShorts/Stamp" {
  // 202: a lit surface that also takes the picture of one projector. A point inside the projector's box reads the picture at the point's place in the box; nothing else about the surface matters.
  // _Recv is the name tag: 1 this object takes the picture, 0 it does not. The projector (box, picture, how far the stamping has come) is shared by every object.
  Properties { _BaseMap ("Base", 2D) = "white" {} _Base ("Colour", Color) = (1,1,1,1) _Recv ("Takes the picture", Float) = 1 }
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
      #pragma multi_compile_fragment _ _SHADOWS_SOFT
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
      TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_StampTex); SAMPLER(sampler_StampTex);
      float4 _Base; float _Recv; float4x4 _StampBox; float _StampOn, _StampFrom; float4 _StampCol;
      struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; };
      struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; float2 uv : TEXCOORD1; float3 w : TEXCOORD2; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.uv = i.uv; return o; }
      float4 frag(V i) : SV_Target {
        float3 n = normalize(i.n); float3 base = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb * _Base.rgb;
        float3 q = mul(_StampBox, float4(i.w, 1)).xyz; // inside the box every coordinate is between -0.5 and 0.5; y runs along the projection
        float a = SAMPLE_TEXTURE2D_LOD(_StampTex, sampler_StampTex, q.xz + 0.5, 0).a;
        a *= _StampOn * _Recv * step(max(abs(q.x), max(abs(q.y), abs(q.z))), 0.5) * step(_StampFrom, q.y);
        base = lerp(base, _StampCol.rgb, a);
        Light l = GetMainLight(TransformWorldToShadowCoord(i.w)); float d = saturate(dot(n, l.direction)) * l.shadowAttenuation;
        float3 col = base * (0.42 + 0.34 * saturate(n.y * 0.5 + 0.5) + 0.75 * d * l.color); return float4(col + _StampCol.rgb * a * 0.12, 1);
      }
      ENDHLSL
    }
    UsePass "Universal Render Pipeline/Lit/ShadowCaster"
  }
}
