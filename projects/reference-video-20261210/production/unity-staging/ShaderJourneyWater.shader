Shader "Yamyam/ShaderJourney/Water"
{
 Properties { _Height("Actual simulation height",2D)="black"{} _Amplitude("Displacement metres",Float)=0.35 _Resolution("Grid resolution",Float)=128 _WorldSize("Surface width metres",Float)=3 }
 SubShader {
 Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
 Pass {
 Tags { "LightMode"="UniversalForward" }
 HLSLPROGRAM
 #pragma vertex Vert
 #pragma fragment Frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
 TEXTURE2D(_Height); SAMPLER(sampler_Height);
 CBUFFER_START(UnityPerMaterial)
 float _Amplitude,_Resolution,_WorldSize;
 CBUFFER_END
 struct A { float4 p:POSITION;float2 uv:TEXCOORD0; };
 struct V { float4 p:SV_POSITION;float2 uv:TEXCOORD0;float3 w:TEXCOORD1; };
 V Vert(A a) {
  V o;
  float h=SAMPLE_TEXTURE2D_LOD(_Height,sampler_Height,a.uv,0).r;
  a.p.y+=h*_Amplitude;o.w=TransformObjectToWorld(a.p.xyz);o.p=TransformWorldToHClip(o.w);
  o.uv=a.uv;return o;
 }
 half4 Frag(V i):SV_Target {
  float e=1.0/_Resolution;
  float hx=SAMPLE_TEXTURE2D_LOD(_Height,sampler_Height,i.uv+float2(e,0),0).r-SAMPLE_TEXTURE2D_LOD(_Height,sampler_Height,i.uv-float2(e,0),0).r;
  float hz=SAMPLE_TEXTURE2D_LOD(_Height,sampler_Height,i.uv+float2(0,e),0).r-SAMPLE_TEXTURE2D_LOD(_Height,sampler_Height,i.uv-float2(0,e),0).r;
  float3 n=TransformObjectToWorldNormal(normalize(float3(-hx*_Amplitude,2*e*_WorldSize,-hz*_Amplitude)));
  Light light=GetMainLight();float3 v=GetWorldSpaceNormalizeViewDir(i.w);
  float d=saturate(dot(n,light.direction));float s=pow(saturate(dot(n,normalize(light.direction+v))),72);
  return half4(float3(0.025,0.22,0.27)*(0.3+0.7*d)+light.color*s*0.7,1);
 }
 ENDHLSL
 }
 }
}
