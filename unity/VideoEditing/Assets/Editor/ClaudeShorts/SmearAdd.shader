Shader "ClaudeShorts/SmearAdd" {
  // Adds one picture into a running sum: many moments during one exposure make one photograph.
  Properties { _MainTex ("Tex", 2D) = "black" {} _W ("Weight", Float) = 1 }
  SubShader {
    Pass {
      Cull Off ZTest Always ZWrite Off Blend One One
      CGPROGRAM
      #pragma vertex vert_img
      #pragma fragment frag
      #include "UnityCG.cginc"
      sampler2D _MainTex; float _W;
      float4 frag(v2f_img i) : SV_Target { return float4(tex2D(_MainTex, i.uv).rgb * _W, _W); }
      ENDCG
    }
  }
}
