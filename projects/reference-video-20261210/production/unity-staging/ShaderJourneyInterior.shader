Shader "Yamyam/ShaderJourney/Interior"
{
 SubShader {Tags {"RenderType"="Opaque" "RenderPipeline"="UniversalPipeline"}
  Pass { Tags {"LightMode"="UniversalForward"} Cull Off
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   struct A{float4 p:POSITION;float2 uv:TEXCOORD0;};
   struct V{float4 p:SV_POSITION;float2 uv:TEXCOORD0;float3 local:TEXCOORD1;float3 camera:TEXCOORD2;};
   V Vert(A a){V o;o.p=TransformObjectToHClip(a.p.xyz);o.uv=a.uv;o.local=a.p.xyz;o.camera=TransformWorldToObject(GetCameraPositionWS());return o;}
   half4 Frag(V i):SV_Target{
    float edge=min(min(i.uv.x,1-i.uv.x),min(i.uv.y,1-i.uv.y));
    if(edge<.045)return half4(.22,.12,.055,1);
    float3 ray=normalize(i.local-i.camera);ray.z=abs(ray.z);
    float3 origin=float3(i.uv-.5,.0001);
    float3 bound=lerp(float3(-.5,-.5,0),float3(.5,.5,1),step(0,ray));
    float3 safe=(step(0,ray)*2-1)*max(abs(ray),.0001);
    float3 hitTimes=(bound-origin)/safe;float t=min(hitTimes.x,min(hitTimes.y,hitTimes.z));float3 hit=origin+ray*t;
    half3 color=half3(.50,.34,.18);
    if(hit.y<-.499){float stripe=fmod(floor((hit.x+.5)*12)+floor(hit.z*5),2);color=lerp(half3(.20,.12,.055),half3(.32,.20,.10),stripe);}
    else if(hit.y>.499)color=half3(.55,.52,.43);
    else if(hit.z>.999){color=half3(.71,.56,.32);if(abs(hit.x)<.19&&hit.y>-.1&&hit.y<.25)color=half3(.1,.32,.36);}
    else color=half3(.38,.29,.16);
    color*=.68+.32*(1-hit.z);return half4(color,1);
   }
   ENDHLSL
  }
 }
}
