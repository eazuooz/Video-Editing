Shader "Hidden/Yamyam/Lantern014" {
 Properties { _MainTex ("Completed input", 2D) = "black" {} }
 SubShader { Pass {
  Cull Off ZWrite Off ZTest Always
  CGPROGRAM
  #pragma target 3.5
  #pragma vertex vert_img
  #pragma fragment frag
  #include "UnityCG.cginc"
  sampler2D _MainTex;
  float _Stage, _Phase, _TestGrid, _Amount;
  float4 frag(v2f_img i):SV_Target {
    float2 uv=float2(i.uv.x,1-i.uv.y);
    float2 grid=float2(16,12);
    float2 cell=floor(uv*grid);
    float water=step(7.,cell.y);
    float dx=0;
    if (_Stage>=2) dx=2;
    if (_Stage>=3) dx=round(2*sin(cell.y*1.37+_Phase));
    float2 xy=uv;
    if (_TestGrid>0) {
      xy=(float2(clamp(cell.x+water*dx,0.,15.),cell.y)+.5)/grid;
    } else {
      if (_Stage>=3) dx=.44*sin(uv.y*120+_Phase)+.18*sin(uv.y*48-1.6*_Phase);
      xy.x+=water*dx*_Amount/16.;
      xy.y=lerp(uv.y,14./12.-uv.y,water);
    }
    float3 c=tex2Dlod(_MainTex,float4(saturate(xy.x),1-xy.y,0,0)).rgb;
    if (_TestGrid==0) c=lerp(c,c*float3(.80,.84,.94)+float3(.015,.028,.072),water);
    if (_Stage==1) c.b+=_Amount*.12;
    if (_Stage>=4) {
      float a=.045*(1+sin(cell.x*.8+cell.y*1.1+_Phase));
      if (_TestGrid==0) {
        float drift=uv.x*12+_Phase*.55;
        float m=sin(uv.y*29+sin(drift)*1.6+_Phase*.45)+.7*sin(uv.y*15-drift*.42);
        a=smoothstep(-1.2,1.8,m)*.42*(1-smoothstep(.18,.53,abs(uv.y-.47)));
      }
      c=lerp(c,1.,a*(_Stage==4?_Amount:1.));
    }
    if (_Stage>=5) {
      float falloff=saturate(1-length(cell-float2(10,3))/6.);
      if (_TestGrid==0) falloff=saturate(1.-length(xy-float2(10.5/16.,3.5/12.))/.38);
      c+=float3(.32,.22,0)*falloff*falloff*_Amount*(_TestGrid==1?1.:2.35);
    }
    return float4(saturate(c),1.);
  }
  ENDCG
 } }
}
