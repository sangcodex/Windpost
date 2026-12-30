Shader "Windpost/Understreet"
{
    Properties
    {
        _Detail("Ripples",2D)="gray" {}
        _Spill("Clock, speed, head, time",Vector)=(0,0,0,0)
    }
    SubShader
    {
        Tags { "Queue"="Transparent-96" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #include "../../../../Resources/Shaders/LakeLight.hlsl"
            TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
            float4 _Spill;
            struct Vary {float4 clip:SV_POSITION;float3 ws:TEXCOORD0;};
            Vary Vert(float4 p:POSITION)
            {
                Vary v;
                float3 world=TransformObjectToWorld(p.xyz);
                float t=_Spill.w;
                world.y+=(sin(world.x*2.23+world.z*1.11+t*1.73)+cos(world.z*2.31-t*1.876))*(.007+abs(_Spill.y)*.009);
                v.ws=world;
                v.clip=TransformWorldToHClip(world);
                return v;
            }
            half4 Frag(Vary v):SV_Target
            {
                float2 p=v.ws.xz;
                float2 gaze=float2(0.,-3.)-p;
                float t=_Spill.w;
                float2 x=p+normalize(gaze+float2(.001,.002))*_Spill.x;
                half4 a=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,x*.17+float2(.03,-.061)*t);
                half4 b=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,x.yx*.39+float2(.052,.013)*t+a.rg*.05);
                half2 ripple=(a.ra+b.br-1.)*.18;
                float water=abs(_Spill.y);
                float drain=abs(abs(p.x)-2.182);
                float r=length(float2(drain,p.y+.822));
                float flow=sin(r*22+t*11+7*ripple.y);
                float whirl=exp(-r*.832)*water;
                ripple.y+=.081*flow*whirl;
                half3 n=normalize(half3(ripple.x,1,ripple.y));
                half3 vdir=SafeNormalize(GetCameraPositionWS()-v.ws);
                half rim=pow(1-saturate(dot(n,vdir)),3.);
                half3 shine=Lanterns(v.ws,n);
                half3 green=lerp(half3(.015,.194,.199),half3(.003,.063,.107),_Spill.z);
                half3 copper=half3(.944,.468,.19);
                float2 reflected=p+ripple*2.67;
                float fleck=sin(4.69*reflected.x+sin(reflected.y*.631)*2.11)*.5+.5;
                float bright=pow(saturate(fleck),13.)*(.089+.3*rim);
                float froth=pow(saturate(.43+flow*.49+b.a*.2),3.)*whirl;
                half3 lit=green*(.654+a.a*.4)+shine*.131;
                lit+=lerp(half3(.107,.681,.747),copper,saturate(reflected.y*.082))*bright;
                lit+=half3(.053,.114,.137)*rim+half3(.382,.718,.676)*froth;
                return half4(lit,min(.966,.61+.17*rim+.073*_Spill.z+.328*froth));
            }
            ENDHLSL
        }
    }
}
