Shader "Yamyam/Grass032" {
 Properties { _MainTex ("Blades",2D)="white" {} }
 SubShader {
  Cull Off ZWrite On ZTest LEqual Blend Off
  Pass {
   CGPROGRAM
   #pragma target 3.0
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   struct V { float4 pos:POSITION; float4 color:COLOR; float2 uv:TEXCOORD0; };
   struct F { float4 pos:SV_POSITION; float4 color:COLOR; float2 uv:TEXCOORD0; };
   F vert(V i) { F o; o.pos=UnityObjectToClipPos(i.pos); o.color=i.color; o.uv=i.uv; return o; }
   sampler2D _MainTex;
   float4 frag(F f):SV_Target {
    float4 c=tex2D(_MainTex, f.uv)*f.color;
    clip(c.a-.49);
    return c;
   }
   ENDCG
  }
  Pass {
   CGPROGRAM
   #pragma target 4.5
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #include "UnityCG.cginc"
   struct V { float4 pos:POSITION; float4 color:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct F { float4 pos:SV_POSITION; float4 color:COLOR; };
   F vert(V i) {
    UNITY_SETUP_INSTANCE_ID(i);
    F o;
    o.pos=UnityObjectToClipPos(i.pos);
    o.color=i.color;
    return o;
   }
   float4 frag(F f):SV_Target {return f.color;}
   ENDCG
  }
 }
}
