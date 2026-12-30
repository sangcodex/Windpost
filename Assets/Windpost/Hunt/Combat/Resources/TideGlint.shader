Shader "Windpost/TideGlint"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+11" }
        ZWrite Off Cull Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Varying { float4 clip:SV_POSITION; half4 tint:COLOR; half2 aperture:TEXCOORD0; };
            Varying Vert(float3 positionOS:POSITION, half4 tint:COLOR, half2 aperture:TEXCOORD0)
            {
                Varying v;
                v.clip=TransformObjectToHClip(positionOS);
                v.tint=tint;
                v.aperture=aperture;
                return v;
            }
            half4 Frag(Varying v):SV_Target
            {
                half dim=saturate(1.0h-dot(v.aperture,v.aperture));
                return half4(v.tint.rgb*1.48,v.tint.a*dim*dim);
            }
            ENDHLSL
        }
    }
}
