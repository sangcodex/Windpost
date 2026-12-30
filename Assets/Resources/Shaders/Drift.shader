Shader "Windpost/Drift"
{
    Properties { _Detail("Turbulence", 2D)="gray"{} }
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+4" "DisableBatching"="True"}
        Cull Off ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "LakeLight.hlsl"
            TEXTURE2D(_Detail);SAMPLER(sampler_Detail);
            float4 _BayBrush;
            float4 _Purr;
            struct Attr {float3 p:POSITION; float4 tex:TEXCOORD0; float4 size:TEXCOORD1;};
            struct Interp {float4 clip:SV_POSITION; float2 uv:TEXCOORD0; float4 paint:TEXCOORD1; float3 data:TEXCOORD2;};
            Interp Vert(Attr a)
            {
                Interp v;
                float t=_BayClimate.w;
                float night=_BayClimate.x;
                float season=_BayClimate.y;
                float rain=_BayClimate.z*(1.-step(2.5,_BayClimate.y));
                float2 uv=a.tex.xy;
                float seed=a.tex.z;
                float type=a.tex.w;
                float spin=seed*6.283;
                float4 color=float4(1.,.75,.45,.66);
                float3 p=a.p;
                float2 sz=a.size.xy;
                float2 turn=float2(1.,0.);
                float soft=0;
                if(type<.5)
                {
                    float u=frac(seed+t*.093);
                    float b=t*1.25+seed*43.;
                    p.xz+=float2(sin(b*.72),cos(b*.63))*float2(.87,.69);
                    p.y+=1.11+sin(b)*.59;
                    color=lerp(float4(1.4,.91,.46,.34),float4(3.7,2.9,.49,.91),night);
                    color.a*=.44+.56*sin(b*1.43)*sin(b*1.43);
                    color.a*=1.-.76*rain;
                    soft=.76;
                    sz*=1.+night*.65;
                }
                else if(type<1.5)
                {
                    float age=frac(seed+t*(.19+a.size.z*.055));
                    p.y+=age*3.4;
                    p.xz+=lerp(float2(1.96,.14),_HuntWind.xy*1.94,_HuntWind.w)*float2(age*age,age);
                    p.xz+=float2(sin(t*1.44+seed)*.24,sin(t*.8)*.48)*age;
                    sz*=.34+1.43*age;
                    soft=1;
                    turn=float2(cos(spin+t*.49),sin(spin+t*.49));
                    color=float4(lerp(float3(1.,.92,.79),float3(.36,.41,.537),night),.32*(1-age)*smoothstep(.0,.23,age));
                }
                else if(type<2.5)
                {
                    float age=frac(seed+t*(.073+a.size.z*.044));
                    p.y+=(1.-age)*9.;
                    p.xz+=float2(sin(t*1.39+seed*44)*.43+age*1.71,cos(t*.738+seed*9.)*.55+age*.42);
                    p.xz+=(_HuntWind.xy-float2(.92,.24))*age*1.68*_HuntWind.w;
                    float angle=spin+t*(1.2+a.size.z*1.58);
                    turn=float2(cos(angle),sin(angle));
                    color=float4(1.17,.63,.694,.87);
                    if(season>.5)color=float4(.783,.85,.25,.66);
                    if(season>1.5)color=float4(1.13,.451,.123,.88);
                    if(season>2.5){color=float4(1.,1.,1.,.928);soft=.5;}
                    else sz.y*=.45+.51*sin(t*2.+seed*6.28);
                    color.a*=sin(age*3.14)*(1-night*.23);
                    if(season<2.5 && a.size.w>.27)color.a=0.;
                    if(season>.5 && season<1.5)color.a*=.26;
                }
                else if(type<3.5)
                {
                    float age=frac(seed+t*(.77+a.size.z*.4));
                    p.y+=(1.-age)*13.;
                    p.x+=age*1.3;
                    turn=float2(.995,.10);
                    color=float4(.61,.78,.83,.31*rain*sin(age*3.14));
                }
                else if(type<4.5)
                {
                    float u=max(0.,t-_BayBrush.w);
                    float3 vel=normalize(a.p)*(.73+a.size.z*2.2);
                    p=_BayBrush.xyz+vel*u+float3(.0,u*2.9-u*u*6.2,.0);
                    float b=spin+t*8;
                    turn=float2(cos(b),sin(b));
                    color=float4(2.1,1.19,.38,saturate(1-u*1.26));
                    sz*=1.-saturate(u*.9);
                }
                else
                {
                    p=_Purr.xyz;
                    float age=2.27-_Purr.w;
                    p.y+=.638+age*.35;
                    sz*=.85+.12*sin(age*10.);
                    color=float4(1.45,.14,.26,smoothstep(.03,.39,age)*smoothstep(.0,.5,_Purr.w));
                }
                float2 xy=(turn*uv.x*sz.x+float2(-turn.y,turn.x)*uv.y*sz.y);
                float3 wp=p+mul((float3x3)UNITY_MATRIX_I_V,float3(xy,0));
                v.clip=TransformWorldToHClip(wp);
                v.uv=uv;
                v.paint=color;
                v.data=float3(soft,type,seed);
                return v;
            }
            half4 Frag(Interp v):SV_Target
            {
                float d=length(v.uv);
                float type=v.data.y;
                float n=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,v.uv*.107+v.data.z*2.31+_BayClimate.w*.019).r;
                float a=1.-smoothstep(max(.05,.78-v.data.x),1.,d);
                if(type>.5 && type<1.5)a*=.52+.57*n;
                if(type<.5)a+=.87*(1.-smoothstep(.06,.29,d));
                if(type>4.5)
                {
                    float2 p=v.uv;
                    p.y-=.472*sqrt(abs(p.x));
                    a=1.-smoothstep(.515,.64,length(p+float2(0,.13)));
                }
                return half4(v.paint.rgb,saturate(v.paint.a*a));
            }
            ENDHLSL
        }
    }
}
