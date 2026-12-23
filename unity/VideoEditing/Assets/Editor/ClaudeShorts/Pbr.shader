Shader "ClaudeShorts/Pbr" {
  // 180: one ball and one hand-written lighting formula. Global weights switch its parts on one at a time:
  // shading from the lamp, the highlight, and the reflection of the surroundings. Roughness and metal are per ball.
  // The surroundings come from a cube picture that the scene really captures from the ball's place; rougher balls read a blurrier level of it.
  Properties { _Base ("Base", Color) = (1,1,1,1) _Rough ("Rough", Range(0,1)) = 0.3 _Metal ("Metal", Range(0,1)) = 0 }
  SubShader {
    Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Fwd" Tags { "LightMode"="UniversalForward" }
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      CBUFFER_START(UnityPerMaterial) float4 _Base; float _Rough, _Metal; CBUFFER_END
      float _PbrShade, _PbrSpec, _PbrEnv, _PbrMips; float3 _PbrSun; float4 _PbrSunCol;
      TEXTURECUBE(_PbrCube); SAMPLER(sampler_PbrCube);
      struct A { float4 p : POSITION; float3 n : NORMAL; };
      struct V { float4 p : SV_POSITION; float3 n : TEXCOORD0; float3 w : TEXCOORD1; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); return o; }
      float4 frag(V i) : SV_Target {
        float3 N = normalize(i.n), V_ = normalize(_WorldSpaceCameraPos - i.w), L = normalize(_PbrSun), H = normalize(L + V_);
        float ndl = saturate(dot(N, L)), ndv = max(dot(N, V_), 1e-3), ndh = saturate(dot(N, H)), vdh = saturate(dot(V_, H));
        float3 base = _Base.rgb; float r = clamp(_Rough, 0.05, 1), a = r * r, a2 = a * a;
        // highlight: how many tiny facets face halfway between lamp and eye (D), how many are hidden (G), how much is reflected at this angle (F)
        float d = ndh * ndh * (a2 - 1) + 1; float D = a2 / (PI * d * d);
        float k = (r + 1) * (r + 1) / 8; float G = (ndl / (ndl * (1 - k) + k)) * (ndv / (ndv * (1 - k) + k));
        float3 F0 = lerp(float3(0.04, 0.04, 0.04), base, _Metal); float3 F = F0 + (1 - F0) * pow(1 - vdh, 5);
        float3 spec = D * G * F / (4 * ndl * ndv + 1e-4);
        // what is not reflected goes inside and comes back as the ball's own colour; a metal keeps none of it
        float3 kd = (1 - F) * (1 - _Metal);
        float3 amb = SAMPLE_TEXTURECUBE_LOD(_PbrCube, sampler_PbrCube, N, _PbrMips).rgb + 0.06;
        float3 lit = kd * base * (_PbrSunCol.rgb * ndl / PI + amb * 0.9);
        lit += spec * _PbrSunCol.rgb * ndl * _PbrSpec;
        float3 R = reflect(-V_, N); float3 env = SAMPLE_TEXTURECUBE_LOD(_PbrCube, sampler_PbrCube, R, r * (_PbrMips - 1.0)).rgb;
        // the picture clips every lamp to plain white; lamps are far brighter than painted walls, so the brightest parts are lifted again
        env *= 1 + 2.5 * smoothstep(0.55, 0.95, dot(env, float3(0.3, 0.6, 0.1)));
        float3 Fr = F0 + (max(float3(1 - r, 1 - r, 1 - r), F0) - F0) * pow(1 - ndv, 5);
        lit += env * Fr * _PbrEnv;
        float3 flat = base * 0.82;
        return float4(lerp(flat, lit, _PbrShade), 1);
      }
      ENDHLSL
    }
    UsePass "Universal Render Pipeline/Lit/ShadowCaster"
  }
}
