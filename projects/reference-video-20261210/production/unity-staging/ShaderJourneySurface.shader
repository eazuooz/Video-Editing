Shader "Yamyam/ShaderJourney/Surface"
{
    Properties
    {
        _BaseMap("Albedo",2D)="white"{}
        _BaseColor("Tint",Color)=(1,1,1,1)
        _Mode("0 Lit 1 Solid 2 UV 3 Normal 4 LinearDepth 5 Dissolve",Float)=0
        _Cut("Dissolve",Range(0,1))=0
        _DepthMax("Linear view depth maximum (metres)",Float)=35
        _ZTest("Depth test",Float)=4
        _ZWrite("Depth write",Float)=1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            ZTest [_ZTest] ZWrite [_ZWrite] Cull Back
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 positionOS:POSITION; float3 normalOS:NORMAL; float2 uv:TEXCOORD0; float4 color:COLOR; };
            struct V { float4 positionCS:SV_POSITION; float3 world:TEXCOORD0; float3 normal:TEXCOORD1; float2 uv:TEXCOORD2; float eye:TEXCOORD3; float4 color:COLOR; };
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST,_BaseColor; float _Mode,_Cut,_DepthMax,_ZTest,_ZWrite;
            CBUFFER_END
            V Vert(A a) { V o; o.world=TransformObjectToWorld(a.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.world);o.normal=TransformObjectToWorldNormal(a.normalOS);o.uv=TRANSFORM_TEX(a.uv,_BaseMap);o.eye=-TransformWorldToView(o.world).z;o.color=a.color;return o; }
            half4 Frag(V i):SV_Target
            {
                float3 n=normalize(i.normal); float3 c=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb*_BaseColor.rgb;
                if(_Mode>0.5&&_Mode<1.5)return half4(_BaseColor.rgb,1);
                if(_Mode>1.5&&_Mode<2.5)return half4(frac(i.uv),0.2,1);
                if(_Mode>2.5&&_Mode<3.5)return half4(n*0.5+0.5,1);
                if(_Mode>3.5&&_Mode<4.5){float d=saturate(i.eye/max(_DepthMax,0.01));return half4(d,d,d,1);}
                if(_Mode>5.5&&_Mode<6.5)return half4(i.color.rgb,1);
                if(_Mode>4.5&&_Mode<5.5){float noise=frac(sin(dot(floor(i.world*15),float3(12.9898,78.233,37.719)))*43758.5453);clip(noise-_Cut);}
                Light mainLight=GetMainLight();float diffuse=saturate(dot(n,mainLight.direction));
                return half4(c*(0.13+mainLight.color*diffuse),1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R Cull Back
            HLSLPROGRAM
            #pragma vertex VertDepth
            #pragma fragment FragDepth
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct A { float4 positionOS:POSITION; };
            struct V { float4 positionCS:SV_POSITION; float3 world:TEXCOORD0; };
            CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST,_BaseColor; float _Mode,_Cut,_DepthMax,_ZTest,_ZWrite;
            CBUFFER_END
            V VertDepth(A a){V o;o.world=TransformObjectToWorld(a.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.world);return o;}
            half4 FragDepth(V i):SV_Target{
                if(_Mode>4.5&&_Mode<5.5){float noise=frac(sin(dot(floor(i.world*15),float3(12.9898,78.233,37.719)))*43758.5453);clip(noise-_Cut);}
                return 0;
            }
            ENDHLSL
        }
    }
}
