Shader "Windpost/Squall"
{
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+3" "DisableBatching"="True"}
        Cull Off ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "../../../../Resources/Shaders/LakeLight.hlsl"
            struct Pin { float3 p:POSITION; float3 n:NORMAL;float2 corner:TEXCOORD0;float4 time:TEXCOORD1;float2 wind:TEXCOORD2; };
            struct Outgoing { float4 clip:SV_POSITION; float2 uv:TEXCOORD0; half4 color:TEXCOORD1; float3 shape:TEXCOORD2; };
            Outgoing Vert(Pin a)
            {
                Outgoing o;
                float x=a.corner.x, y=a.corner.y;
                float age=_BayClimate.w-a.time.x;
                float kind=a.time.y;
                float sea=step(2.8,kind);
                float duration=.118+.279*sea;
                float seed=a.time.z;
                o.uv=a.corner;
                o.color=half4(.71,.814,.89,.0);
                o.shape=float3(-1,kind,seed);
                if(age<-a.time.w || age>duration || a.time.w<=0)
                {
                    o.clip=float4(4,4,4,1);
                    return o;
                }
                float3 eye=GetCameraPositionWS();
                float3 p=a.p;
                if(age<0)
                {
                    float3 v=float3(a.wind.x,-16.2-4.16*seed,a.wind.y);
                    float3 axis=normalize(v);
                    p+=age*v;
                    float3 side=SafeNormalize(cross(eye-p,axis));
                    float breadth=clamp(length(eye-p)*.00086,.0046,.0143);
                    p+=x*breadth*side+y*(.081+.098*seed)*axis;
                    o.color.a=(.33+.37*seed)*smoothstep(.01,.09,age+a.time.w);
                }
                else
                {
                    float u=age/duration;
                    float span=lerp(.068,.19,sea)*(.63+.52*seed);
                    float3 side=SafeNormalize(cross(eye-p,a.n));
                    float3 face=SafeNormalize(cross(a.n,side));
                    p+=a.n*(.015+sea*.035);
                    p+=side*x*span;
                    p+=lerp(a.n,face,sea)*y*span;
                    if(kind<.5)o.color.rgb=half3(.52,.57,.46);
                    if(kind>1.5 && kind<2.5)o.color.rgb=half3(.94,.78,.51);
                    o.color.a=lerp(.64,.51,sea)*(1.-u);
                    o.shape.x=u;
                }
                o.color.a*=smoothstep(.65,2.19,length(eye-p))*(1.-smoothstep(12.,23.,length(eye-p)));
                o.color.rgb*=lerp(half3(1.04,1.04,1.08),half3(.44,.52,.64),_BayClimate.x);
                o.clip=TransformWorldToHClip(p);
                return o;
            }
            half4 Frag(Outgoing i):SV_Target
            {
                float u=i.shape.x;
                float2 p=i.uv;
                half mask=0;
                if(u<0)
                {
                    mask=saturate(1.-abs(p.x))*saturate(1.27-abs(p.y));
                }
                else if(i.shape.y>=2.8)
                {
                    float d=length(p);
                    float width=max(.046,fwidth(d)*.62);
                    float ring=abs(d-u*.85-.104);
                    mask=(1.-smoothstep(.01,width+.014,ring))*.91;
                    mask+=.77*(1.-smoothstep(.0,.19,d))*(1.-u);
                }
                else
                {
                    float amplitude=lerp(.48,1.,step(.55,i.shape.y));
                    float2 df=float2(abs(p.x)-(.07+.63*u),p.y-amplitude*3.27*u*(1.-u));
                    mask=1.-smoothstep(.025,.287,length(df));
                    mask+=.47*(1.-smoothstep(.02,.36,length(p)));
                }
                return half4(i.color.rgb,i.color.a*saturate(mask));
            }
            ENDHLSL
        }
    }
}
