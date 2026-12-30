Shader "Windpost/Seventh Reflection"
{
    Properties { _Voyage("Time, branch, drift, reach",Vector)=(0,0,0,0) }
    SubShader
    {
        Tags { "Queue"="Transparent+30" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        ZWrite Off Cull Off Blend One One
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Project
            #pragma fragment LightPath
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            float4 _Voyage;
            CBUFFER_END
            struct Interpolant { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; float2 mark:TEXCOORD1; };
            Interpolant Project(float3 p:POSITION,float2 uv:TEXCOORD0,float2 mark:TEXCOORD1)
            {
                Interpolant o;
                o.pos=TransformObjectToHClip(p);
                o.uv=uv; o.mark=mark;
                return o;
            }
            half4 LightPath(Interpolant i):SV_Target
            {
                float t=_Voyage.x;
                float x=i.uv.x*2-1, y=i.uv.y;
                float2 p=float2(x,y*2-1);
                float dawn=smoothstep(.72,.99,t-i.mark.x*.195);
                float pulse=.95+.05*sin(2.9*t+i.mark.x);
                float3 gold=float3(1,.501,.124);
                if(i.mark.y<.5)
                {
                    float d=length(p);
                    float rays=exp(-64*min(abs(p.x),abs(p.y)))*saturate(1-2*d);
                    return half4(gold*dawn*pulse*(exp(-d*4.9)+5*exp(-d*24)+rays*.88),0);
                }
                float ripple=sin(y*111+t*2.1)+.42*sin(y*269-t*3.1)+.19*sin(y*419+t);
                if(i.mark.y<1.5)
                {
                    float fall=1-y;
                    float fleck=smoothstep(-.12,.75,sin(240*y+1.7*t+ripple*2+x*2));
                    return half4(gold*fall*dawn*fleck*exp(-abs(x+ripple*.18)*6)*1.76,0);
                }
                float route=smoothstep(3.42,3.95,t-y*.81);
                float offset=sin(y*4.7+t*.32)*.08+_Voyage.z*(1-y)*.48;
                float trail=abs(abs(x+offset+.018*ripple)-_Voyage.y*y*.42);
                float sparks=smoothstep(.2,.98,sin(418*y+4*ripple+t*2.1+12*x));
                float dash=abs(frac(y*9+t*.32)-.5);
                float glyph=abs(trail*4+dash-.22);
                float light=exp(-trail*22)*(.28+sparks)+.54*exp(-glyph*61);
                float falloff=smoothstep(0,.14,y)*(1-smoothstep(.84,1,y));
                float3 tint=lerp(float3(.118,.78,.83),gold,y*.84);
                return half4(tint*light*route*falloff*(1.4+_Voyage.w),0);
            }
            ENDHLSL
        }
    }
}
