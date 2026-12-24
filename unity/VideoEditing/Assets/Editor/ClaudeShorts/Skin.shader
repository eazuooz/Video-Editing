Shader "ClaudeShorts/Skin" {
  // 165: the arm's surface. Shows either one skin colour or the colour each point carries (which bones it listens to),
  // draws the grid of points on top, and paints the inside of the hollow tube dark so a gap in the surface reads as a gap.
  SubShader {
    Tags { "RenderType"="Opaque" "Queue"="Geometry" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
      float4 _SkinBase, _SkinInside, _SkinLine, _SkinCount; float _SkinMix, _SkinGrid;
      struct A { float4 p : POSITION; float3 n : NORMAL; float4 c : COLOR; float2 uv : TEXCOORD0; };
      struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; float4 c : COLOR; float2 uv : TEXCOORD1; float3 w : TEXCOORD2; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.uv = i.uv; return o; }
      float4 frag(V i, bool front : SV_IsFrontFace) : SV_Target {
        float3 n = normalize(i.n) * (front ? 1.0 : -1.0);
        Light l = GetMainLight();
        float3 base = front ? lerp(_SkinBase.rgb, i.c.rgb, _SkinMix) : _SkinInside.rgb;
        float ndl = saturate(dot(n, l.direction));
        float3 v = normalize(GetWorldSpaceViewDir(i.w)); float rim = pow(1 - saturate(dot(n, v)), 3);
        float3 col = base * (0.4 + 0.8 * ndl) + rim * 0.06;
        float2 q = i.uv * _SkinCount.xy; float2 g = 0.5 - abs(frac(q) - 0.5); float2 fw = max(fwidth(q), 1e-5);
        float ln = 1 - saturate(min(g.x / fw.x, g.y / fw.y) / 1.3);
        col = lerp(col, _SkinLine.rgb, ln * _SkinGrid * (front ? 1.0 : 0.3));
        return float4(col, 1);
      }
      ENDHLSL
    }
    UsePass "Universal Render Pipeline/Lit/ShadowCaster"
  }
}
