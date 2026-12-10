Shader "Hidden/Yamyam/ShaderJourney/Post"
{
 Properties { _MainTex("Input",2D)="black"{} _Source("Original scene",2D)="black"{} _DepthTex("Linear eye depth /55",2D)="black"{} _Threshold("Bright pass threshold",Float)=0.72 _Direction("Blur direction",Vector)=(1,0,0,0) _Focus("Focus distance /55",Float)=0.19 _Mode("0 bright 1 blur 2 add 3 depth blur",Float)=0 }
 SubShader { Tags { "RenderType"="Opaque" } ZTest Always ZWrite Off Cull Off
  Pass { HLSLPROGRAM
   #pragma vertex vert_img
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _MainTex,_Source,_DepthTex;
   float4 _MainTex_TexelSize,_Direction;
   float _Threshold,_Focus,_Mode;
   half4 frag(v2f_img i):SV_Target {
    if(_Mode>3.5){float d=tex2D(_MainTex,i.uv).r;float depthValue=LinearEyeDepth(d)/55;return half4(depthValue,depthValue,depthValue,1);}
    half3 c=tex2D(_MainTex,i.uv).rgb;
    if(_Mode<0.5){float b=max(c.r,max(c.g,c.b));return half4(c*saturate((b-_Threshold)/max(1e-4,1-_Threshold)),1);}
    if(_Mode<1.5){
     half3 result=c*.227027;float2 delta=_MainTex_TexelSize.xy*_Direction.xy;
     result+=(tex2D(_MainTex,i.uv+delta*1.384615).rgb+tex2D(_MainTex,i.uv-delta*1.384615).rgb)*.316216;
     result+=(tex2D(_MainTex,i.uv+delta*3.230769).rgb+tex2D(_MainTex,i.uv-delta*3.230769).rgb)*.070270;
     return half4(result,1);
    }
    half3 source=tex2D(_Source,i.uv).rgb;
    if(_Mode<2.5)return half4(source+c*.75,1);
    float depth=tex2D(_DepthTex,i.uv).r;
    return half4(lerp(source,c,saturate(abs(depth-_Focus)*35)),1);
   }
   ENDHLSL
  }
 }
}
