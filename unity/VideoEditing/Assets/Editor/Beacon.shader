Shader "Hidden/Yamyam/Beacon"
{
    Properties
    {
        _Shade("Pigment", Color)=(1,1,1,1)
        _Mode("Response", Float)=0
        _Amount("Pulse", Range(0,1))=0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Shade;
            float _Mode;
            float _Amount;
            CBUFFER_END
            struct Data { float4 clip : SV_POSITION; float3 normal : TEXCOORD0; };
            Data vert(float3 position : POSITION, float3 normal : NORMAL)
            {
                Data s;
                s.clip=TransformObjectToHClip(position);
                s.normal=TransformObjectToWorldNormal(normal);
                return s;
            }
            half4 frag(Data input) : SV_Target
            {
                float3 n=normalize(input.normal);
                float key=dot(n,normalize(float3(-0.48,0.8,-0.67)));
                float light=0.36+0.37*smoothstep(-0.2,-0.16,key)+0.34*smoothstep(0.38,0.4,key);
                float3 base=_Shade.rgb*light;
                // Parallel viewing rays for this fixed orthographic camera.
                float edge=1.0-saturate(dot(n,float3(0,0,-1)));
                float3 result=base;
                if(_Mode<0.5) result=base+_Amount;
                else if(_Mode<1.5) result=lerp(base,edge>0.32?float3(.009,.015,.037):float3(.91,.96,1),_Amount);
                else if(_Mode<2.5) result=lerp(base,key>0.35?float3(.91,.96,1):base*.56,_Amount);
                else if(_Mode<3.5) result=base+float3(1,.58,.024)*_Amount;
                else result=base+float3(.11,.86,1)*smoothstep(.23,.62,edge)*_Amount;
                return half4(saturate(result),1);
            }
            ENDHLSL
        }
    }
}
