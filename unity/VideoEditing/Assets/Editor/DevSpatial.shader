Shader "Yamyam/SpatialLab" {
 SubShader { Pass {
  Cull Off ZWrite On ZTest LEqual Blend SrcAlpha OneMinusSrcAlpha
  CGPROGRAM
  #pragma vertex vert
  #pragma fragment frag
  #include "UnityCG.cginc"
  float _Bend, _From;
  struct input0 {float4 pos:POSITION;float4 c:COLOR;};
  struct result {float4 pos:SV_POSITION;float4 c:COLOR;};
  result vert(input0 v){
   result o;
   float d=max(v.pos.z-_From,0.0);
   v.pos.y-=_Bend*d*d;
   o.pos=UnityObjectToClipPos(v.pos);o.c=v.c;
   return o;
  }
  float4 frag(result o):SV_Target{return o.c;}
  ENDCG
 } }
}
