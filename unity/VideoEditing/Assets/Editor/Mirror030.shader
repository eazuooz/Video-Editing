Shader "Yamyam/Mirror030" {
 SubShader { Pass {
  Cull Off ZWrite On ZTest LEqual Blend Off
  CGPROGRAM
  #pragma target 4.5
  #pragma vertex vert
  #pragma fragment frag
  #include "UnityCG.cginc"
  sampler2D _Image;
  samplerCUBE _Room;
  float4 _Crop;
  float _Mode, _Fade, _EyeX, _Reveal;
  struct V {float4 v:POSITION;float4 c:COLOR;float2 uv:TEXCOORD0;};
  struct F {float4 clip:SV_POSITION;float3 p:TEXCOORD0;float4 c:COLOR;float2 uv:TEXCOORD1;};
  F vert(V i){
   F o;o.clip=UnityObjectToClipPos(i.v);
   o.p=i.v.xyz;o.c=i.c;o.uv=i.uv;
   return o;
  }
  // The first pass stores eye-space distance in alpha, in metres.
  // The immediate-mode GL projection used for these render targets stores bottom-up UVs.
  float _Focal;
  float2 address(float2 u){return u;}
  float2 screen(float3 r){return .5 + r.xy*(_Focal/max(.001,-r.z));}
  float3 trace(float3 start,float3 dir,float3 blank) {
   float weight=0;
   float3 col=blank;
   [loop] for(int i=1;i<=136;i++) {
    if(i>_Reveal*136)break;
    float3 ray=start+dir*(i*.029);
    float2 uv=screen(ray);
    if(any(uv<=0)||any(uv>=1)||ray.z>=-.15)break;
    float4 scene=tex2Dlod(_Image,float4(address(uv),0,0));
    if(scene.w>0 && abs(scene.w+ray.z)<.021){
     float2 edge=min(uv,1-uv);
     weight=lerp(1,smoothstep(0,.14,min(edge.x,edge.y)),_Fade);
     col=scene.rgb;break;
    }
   }
   return lerp(blank,col,weight);
  }
  float4 frag(F f):SV_Target{
   if(_Mode<.5) return float4(f.c.rgb,4-f.p.z);
   float3 p=f.p-float3(_EyeX,1.05,4);
   if(_Mode<1.5) return float4(tex2D(_Image,address(screen(p))).rgb,1);
   if(_Mode<2.5) return float4(tex2D(_Image,address(_Crop.xy+_Crop.zw*f.uv)).rgb,1);
   if(_Mode<4.5){
    float3 normal=_Mode<3.5?float3(0,0,1):normalize(f.p-float3(0,1.05,2.4));
    float3 r=reflect(normalize(p),normal);
    float fresnel=pow(1-saturate(dot(-normalize(p),normal)),3);
    return float4(lerp(texCUBE(_Room,r).rgb,float3(.95,.95,.78),fresnel*.54),1);
   }
   bool wet=_Mode>5.5;
   float3 r=reflect(normalize(p),wet?float3(0,1,0):float3(0,0,1));
   float3 c=trace(p,r,wet?float3(.06,.24,.38):float3(.11,.19,.29));
   if(wet) c=lerp(c,float3(.20,.72,.86),.19);
   return float4(c,1);
  }
  ENDCG
 } }
}
