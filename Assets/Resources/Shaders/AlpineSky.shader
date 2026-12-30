Shader "Windpost/AlpineSky"
{
    Properties { _Detail("Clouds",2D)="gray"{} }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline" }
        ZWrite Off Cull Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex SkyVert
            #pragma fragment SkyFrag
            #include "LakeLight.hlsl"
            TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
            struct Sky {float4 pos:SV_POSITION;float3 ray:TEXCOORD0;};
            Sky SkyVert(float3 vertex:POSITION)
            {
                Sky v;
                v.pos=TransformObjectToHClip(vertex);
                v.ray=vertex;
                return v;
            }
            half4 SkyFrag(Sky v):SV_Target
            {
                float3 ray=normalize(v.ray);
                float alignment=max(dot(ray,normalize(_BaySun.xyz)),0.);
                float st=_BayClimate.w*.0019;
                float atmosphere=pow(saturate(ray.y+.005),.55);
                float2 uv=ray.xz/(max(ray.y,0.)+.164);
                float2 c=uv*float2(.066,.117)+float2(st,st*.34);
                float4 v0=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,c);
                float4 v1=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,c*2.84+float2(.19-st*.32,.28));
                float mask=v0.r*.78+v1.r*.28;
                float soft=smoothstep(.0,.18,ray.y);
                float cloud=smoothstep(.57-.25*_BayClimate.z,.706,mask)*soft;
                half3 sky=lerp(_BayHaze.rgb*1.07,_BayZenith.rgb,saturate(atmosphere*1.39));
                half3 clouds=lerp(_BayHaze.rgb*1.01,half3(1.66,1.51,1.29),saturate((mask-.48)*3.51)*(1.-_BayClimate.x));
                clouds=lerp(clouds,half3(.32,.41,.47),_BayClimate.z*.73);
                sky=lerp(sky,clouds,cloud*.88);
                float2 grid=frac(uv*71.);
                float2 tile=floor(uv*71.);
                float star=frac(sin(dot(tile,float2(35.559,67.331)))*11642.4);
                sky+=step(.983,star)*_BayClimate.x*soft*(1.-cloud)*smoothstep(.85,1.,1.-length(grid-.5))*.98;
                half3 solar=lerp(half3(1.,.712,.35),half3(.709,.852,1)*.4,_BayClimate.x);
                sky+=solar*(.35*pow(alignment,8.)+.72*pow(alignment,119.)+4.*smoothstep(.99933,.99953,alignment))*(1.-.79*cloud);
                return half4(sky,1);
            }
            ENDHLSL
        }
    }
}
