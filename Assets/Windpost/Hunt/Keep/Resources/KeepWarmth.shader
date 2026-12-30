Shader "Windpost/KeepWarmth"
{
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+1" "DisableBatching"="True"}
        Cull Off ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "../../../../Resources/Shaders/LakeLight.hlsl"
            struct Pin { float3 p:POSITION;float4 uv:TEXCOORD0;float4 size:TEXCOORD1; };
            struct Veil { float4 clip:SV_POSITION; float2 uv:TEXCOORD0;half4 col:TEXCOORD1; float3 effect:TEXCOORD2; };
            Veil Vert(Pin a)
            {
                Veil o;
                float t=_BayClimate.w;
                float2 uv=a.uv.xy;
                float3 p=TransformObjectToWorld(a.p);
                float2 size=a.size.xy;
                float kind=a.uv.z,k=a.uv.w;
                float var=a.size.z,power=a.size.w;
                float angle=t*(1.42+var)+k*21.9;
                float age=frac(k+t*(.42+var*.16));
                float3 eye=GetCameraPositionWS();
                half4 paint=half4(1.,1.,1.,1.);
                float3 r=UNITY_MATRIX_I_V._m00_m10_m20;
                float3 u=UNITY_MATRIX_I_V._m01_m11_m21;
                if(kind<.5)
                {
                    u=float3(0,1.,0);
                    r=SafeNormalize(float3(r.x,.00002,r.z));
                    size.y*=1.+(.17*sin(angle*4.6)+.103*sin(angle*7.7))*power;
                    p.xz+=float2(.128*sin(angle*4.45),.13*cos(angle*3.11))*uv.y*size.y;
                }
                else if(kind<1.5 || kind>2.5 && kind<3.5)
                {
                    p.y+=age*power;
                    p.xz+=float2(.157*cos(angle*2.15),.112*sin(angle*1.43))*age;
                    size*=.47+age*1.03;
                    float alpha=sin(age*3.1416)*(1.-age);
                    paint=kind>2.5?half4(1.18,.919,.669,.267*alpha):half4(.52,.39,.32,.167*alpha);
                }
                else if(kind<2.5)
                {
                    p.y+=age*power;
                    p.xz+=float2(.136*cos(angle*2.6),.172*sin(angle))*age;
                    paint=half4(4.4,1.12,.23,sin(age*3.1416));
                }
                else
                {
                    p+=float3(.18*sin(angle*.83),.264*sin(angle*.62),.26*cos(angle*.62));
                    paint=half4(1.68,1.53,.86,(.43-.157*_BayClimate.x)*pow(.5+.5*cos(angle),1.41));
                }
                p+=r*uv.x*size.x+u*uv.y*size.y;
                float dist=length(p-eye);
                paint.a*=smoothstep(.46,1.18,dist)*(1.-smoothstep(16.,27.,dist));
                o.uv=uv;o.col=paint;
                o.effect=float3(kind,angle,power);
                o.clip=TransformWorldToHClip(p);
                return o;
            }
            half4 Frag(Veil i):SV_Target
            {
                float kind=i.effect.x;
                half4 paint=i.col;
                float2 p=i.uv;
                if(kind<.5)
                {
                    float b=i.effect.y;
                    float wave=.236*sin(p.y*7.21-b*4.72)+.14*sin(p.y*12.56-b*6.1+1.28);
                    float x=p.x+wave*p.y;
                    float r=length(float2(x*(.73+.86*p.y),p.y-.039));
                    r+=.07*sin(p.y*21.7+p.x*12.36-b*6.28)*p.y;
                    float blaze=1.-smoothstep(.39,.96,r);
                    paint.rgb=lerp(half3(2.19,.173,.008),half3(4.46,2.65,.57),blaze*blaze);
                    paint.a=(1.-smoothstep(.588,.975,r))*smoothstep(.0,.11,p.y);
                }
                else
                {
                    float d=length(float2(p.x,p.y*2.-1.));
                    paint.a*=(1.-smoothstep(.02,1.,d));
                }
                return paint;
            }
            ENDHLSL
        }
    }
}
