Shader "Hidden/Yamyam/BubbleSheet"
{
    Properties { _Cluster("Four circles per card", Float) = 0
                 _Guide("Show geometry", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            ZWrite Off
            ZTest Always
            Cull Off
            Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float _Cluster;
            float _Guide;
            CBUFFER_END
            struct Varying {float4 pos:SV_POSITION; float2 uv:TEXCOORD0;};
            Varying vert(float3 positionOS:POSITION,float2 uv:TEXCOORD0){
                Varying o;o.pos=TransformObjectToHClip(positionOS);o.uv=uv;return o;
            }
            float4 frag(Varying i) : SV_Target {
                float2 p=i.uv;
                if(_Guide>.5 && max(abs(p.x),abs(p.y))>.96) return float4(1,.58,.1,1);
                if(_Cluster>.5) p=(p-sign(p)*.46)*(.60/.26);
                float r=length(p);
                float rim=smoothstep(.62,.87,r);
                float shine=1-smoothstep(.08,.26,length(p-float2(-.39,.43)));
                float spec=saturate(.57*rim+shine+.12*p.y);
                float3 rgb=lerp(float3(.014,.51,.98),float3(.8,1,1),spec);
                float a=(.16+.68*rim+.92*shine)*(1-smoothstep(.84,.92,r));
                return float4(rgb,saturate(a));
            }
            ENDHLSL
        }
    }
}
