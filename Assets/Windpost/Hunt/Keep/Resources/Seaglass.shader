Shader "Windpost/Seaglass"
{
    Properties
    {
        _Harbour ("Quay", 2D) = "gray" {}
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+2" }
        Cull Off
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "../../../../Resources/Shaders/LakeLight.hlsl"
            TEXTURE2D(_Harbour); SAMPLER(sampler_Harbour);
            float4x4 _Through;
            half _Lighting;
            struct Pin { float3 p:POSITION;half4 c:COLOR; };
            struct Rays {float4 clip:SV_POSITION;float3 pos:TEXCOORD0;float4 view:TEXCOORD1;half3 tint:TEXCOORD2;};
            Rays Vert(Pin a)
            {
                Rays o;
                o.pos=TransformObjectToWorld(a.p);
                o.clip=TransformWorldToHClip(o.pos);
                o.view=mul(_Through,float4(o.pos,1));
                o.tint=a.c.rgb;
                return o;
            }
            half4 Frag(Rays i):SV_Target
            {
                float2 uv=i.view.xy/max(.001,i.view.w)*.5+.5;
                #if UNITY_UV_STARTS_AT_TOP
                uv.y=1.-uv.y;
                #endif
                if(i.tint.r<.01)
                {
                    if(_Lighting<.5)return half4(.044,.026,.016,1);
                    return half4(SAMPLE_TEXTURE2D(_Harbour,sampler_Harbour,saturate(uv)).rgb,1);
                }
                float3 p=i.pos;
                float2 w=p.xy;
                float ripple=sin(w.x*41.+w.y*17.)*.65+cos(w.x*13.-w.y*7.)*.43;
                float wave=sin(w.y*8.+ripple*.73)*sin(w.x*19.);
                float column=frac(floor(w.x*17.25)*34.3937);
                float x=frac(w.x*17.25)-.5;
                float v=frac(w.y*.92+column*8.1+_BayClimate.w*(.36+.375*column));
                float drop=(1.-smoothstep(.004,.085,abs(x)))*(1.-smoothstep(.022,.41,v))*
                    smoothstep(.22,.28,column)*_BayClimate.z;
                uv+=float2(wave,ripple)*.00086+float2(.003,.0003)*drop;
                half3 harbour=SAMPLE_TEXTURE2D(_Harbour,sampler_Harbour,saturate(uv)).rgb;
                float3 ray=SafeNormalize(p-GetCameraPositionWS());
                float fresnel=pow(saturate(1.-abs(ray.z)),3.);
                half3 soft=lerp(half3(.76,.842,.91),half3(.095,.16,.24),_BayClimate.x);
                half dye=saturate(2.*(1.-min(i.tint.x,i.tint.z))-.36);
                half3 light=lerp(harbour*half3(1.22,1.33,1.392),soft,.056+.173*fresnel);
                half3 glass=light*lerp(half3(1.,1.,1.),i.tint*i.tint,.82*dye);
                glass+=i.tint*(.021+.033*wave+.047*fresnel+.172*drop+dye*(.25-.12*_BayClimate.x));
                return half4(max(0.,glass),1);
            }
            ENDHLSL
        }
    }
}
