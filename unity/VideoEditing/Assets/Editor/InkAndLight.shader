Shader "Hidden/Yamyam/InkAndLight"
{
    Properties
    {
        _Src("Source", Float) = 5
        _Dst("Background", Float) = 10
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            ZWrite Off
            ZTest Always
            Cull Off
            Blend [_Src] [_Dst], One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Vertex { float4 pos : POSITION; float4 rgba : COLOR; };
            struct Screen { float4 pos : SV_POSITION; float4 rgba : COLOR; };
            Screen vert(Vertex v)
            {
                Screen o;
                o.pos = TransformObjectToHClip(v.pos.xyz);
                o.rgba = v.rgba;
                return o;
            }
            float4 frag(Screen input) : SV_Target { return input.rgba; }
            ENDHLSL
        }
    }
}
