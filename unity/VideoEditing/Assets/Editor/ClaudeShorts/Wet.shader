// Road surface for episode 182: dry asphalt that can be darkened, made reflective, given puddles and rings where drops land.
// _ReflTex is the picture from a camera mirrored below the road; it is sampled upside down.
Shader "ClaudeShorts/Wet" {
  Properties { _ReflTex ("Mirror", 2D) = "black" {} _Wet ("Darken", Range(0,1)) = 0 _Refl ("Mirror strength", Range(0,1)) = 0 _Pud ("Puddle size", Range(0,1)) = 0 _Alpha ("Opacity", Range(0,1)) = 1 }
  SubShader {
    Tags { "RenderType"="Transparent" "Queue"="Transparent-100" "RenderPipeline"="UniversalPipeline" }
    Pass {
      Name "Wet" Tags { "LightMode"="UniversalForward" }
      Blend SrcAlpha OneMinusSrcAlpha ZWrite On Cull Off
      HLSLPROGRAM
      #pragma target 4.5
      #pragma vertex vert
      #pragma fragment frag
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      TEXTURE2D(_ReflTex); SAMPLER(sampler_ReflTex);
      CBUFFER_START(UnityPerMaterial) float _Wet, _Refl, _Pud, _Alpha; float4 _ReflTex_ST; CBUFFER_END
      float4 _Puddle[6]; float4 _Drop[160]; int _DropN; float4 _Pool[5]; float4 _PoolC[5]; float4 _Shade[2];
      struct A { float4 p : POSITION; };
      struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; };
      V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); return o; }
      float h21(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
      float vn(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(h21(i), h21(i + float2(1, 0)), f.x), lerp(h21(i + float2(0, 1)), h21(i + 1), f.x), f.y); }
      float puddle(float2 x) {
        float best = -1; float wob = 0.12 * sin(x.x * 3.1 + x.y * 5.0) * sin(x.y * 4.3 + x.x * 2.0);
        for (int i = 0; i < 6; i++) { float2 r = _Puddle[i].zw * max(_Pud, 0.001); best = max(best, 1 - length((x - _Puddle[i].xy) / r) + wob); }
        return smoothstep(0, 0.10, best) * step(0.02, _Pud);
      }
      half4 frag(V i) : SV_Target {
        float2 x = i.w.xz; float3 view = normalize(_WorldSpaceCameraPos - i.w); float dist = length(_WorldSpaceCameraPos - i.w);
        float grain = vn(x * 34) * 0.5 + vn(x * 9) * 0.3 + vn(x * 1.3) * 0.4; float3 base = float3(0.30, 0.315, 0.345) * (0.62 + 0.5 * grain);
        float dash = step(abs(x.y + 1.55), 0.075) * step(frac(x.x / 3.4 + 0.12), 0.56); base = lerp(base, float3(0.86, 0.85, 0.78), dash * 0.9);
        float edge = step(abs(x.y - 2.72), 0.06); base = lerp(base, float3(0.80, 0.66, 0.26), edge * 0.85);
        float3 light = float3(0.30, 0.36, 0.50); for (int k = 0; k < 5; k++) { float2 d = x - _Pool[k].xy; light += _PoolC[k].rgb * exp(-dot(d, d) / (_Pool[k].z * _Pool[k].z)); }
        for (int s = 0; s < 2; s++) { float2 q = abs(x - _Shade[s].xy) / _Shade[s].zw; light *= lerp(0.35, 1, smoothstep(0.75, 1.35, length(q * q))); }
        float pud = puddle(x); float3 col = base * light * lerp(1, 0.40, _Wet) * lerp(1, 0.55, pud);
        float2 slope = 0; float crest = 0;
        for (int n = 0; n < _DropN; n++) { float2 d = x - _Drop[n].xy; float L = length(d), age = _Drop[n].z, r = 0.05 + 0.62 * age, w = 0.017 + 0.012 * age, fade = saturate(1 - age / _Drop[n].w); float g = (L - r) / w, g2 = (L - r * 0.55) / w; if (abs(g) < 3.2 || abs(g2) < 3.2) { float a = exp(-g * g) * fade, a2 = exp(-g2 * g2) * fade * 0.5; slope += d / max(L, 1e-3) * (a * (-g) + a2 * (-g2)); crest += a + a2; } }
        slope *= pud; crest *= pud;
        float2 uv = i.p.xy / _ScreenParams.xy; uv.y = 1 - uv.y; float near = saturate(4.5 / dist);
        float2 off = slope * 0.05 * near + (float2(vn(x * 14), vn(x * 14 + 7)) - 0.5) * float2(0.006, 0.02) * (1 - pud);
        float spread = lerp(0.060, 0.006, pud) * lerp(0.6, 1, near); float3 mirror = 0; float W = 0;
        for (int t = -5; t <= 5; t++) { float w = exp(-t * t * 0.09); mirror += SAMPLE_TEXTURE2D_LOD(_ReflTex, sampler_ReflTex, saturate(uv + off + float2(0, t / 5.0 * spread)), 0).rgb * w; W += w; } mirror /= W;
        float facing = saturate(view.y); float F = 0.30 + 0.70 * pow(1 - facing, 2.2); float k2 = _Refl * F * lerp(0.62, 0.95, pud);
        col = col * (1 - 0.5 * k2) + mirror * k2 * 1.15; col += min(crest, 1.1) * float3(0.34, 0.40, 0.48) * lerp(0.35, 1, _Refl) * 0.52;
        return half4(col, _Alpha);
      }
      ENDHLSL
    }
  }
}
