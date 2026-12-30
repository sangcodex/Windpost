Shader "Windpost/Contact"
{
    SubShader
    {
        Tags { "Queue"="Transparent-89" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        ZWrite Off
        Blend DstColor Zero
        Offset -1,-1
        Cull Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct V {float4 pos:SV_POSITION;float2 uv:TEXCOORD0;};
            V Vert(float4 pos:POSITION,float2 uv:TEXCOORD0)
            {
                V v; v.pos=TransformObjectToHClip(pos.xyz);v.uv=uv*2.-1.;return v;
            }
            half4 Frag(V v):SV_Target
            {
                float alpha=pow(saturate(1.-dot(v.uv,v.uv)),3.35);
                return half4(1.-half3(.58,.60,.55)*alpha,1);
            }
            ENDHLSL
        }
    }
}
