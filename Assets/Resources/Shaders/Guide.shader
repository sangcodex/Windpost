Shader "Windpost/Guide"
{
    Properties { _Tone("Color",Color)=(1,.71,.15,.85) }
    SubShader
    {
        Tags { "Queue"="Transparent+69" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        ZTest Always ZWrite Off Cull Off Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Tone;
            CBUFFER_END
            struct Out { float4 p:SV_POSITION; float2 uv:TEXCOORD0; };
            Out Vert(float4 p:POSITION,float2 uv:TEXCOORD0)
            {
                Out v;v.p=TransformObjectToHClip(p.xyz);v.uv=uv;return v;
            }
            half4 Frag(Out v):SV_Target
            {
                float edge=abs(v.uv.y*2.-1.);
                half4 result=_Tone;
                result.rgb+=.26*smoothstep(.74,.96,edge);
                result.a*=.72+.28*smoothstep(.75,.94,edge);
                return result;
            }
            ENDHLSL
        }
    }
}
