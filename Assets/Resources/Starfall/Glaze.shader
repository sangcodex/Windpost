Shader "Windpost/Starfall"
{
    Properties
    {
        _Pulse("Runes",Float)=1
        _Fibres("Weave and wear",2D)="gray"{}
    }
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
        Cull Off
        Pass
        {
            Name "Gilt"
            Tags {"LightMode"="UniversalForward"}
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_MEDIUM
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Pulse;
            CBUFFER_END
            TEXTURE2D(_Fibres);
            SAMPLER(sampler_Fibres);
            struct Input {float3 p:POSITION; float3 n:NORMAL; half4 col:COLOR; float4 trim:TEXCOORD0;};
            struct Output {float4 pos:SV_POSITION; float3 world:TEXCOORD0; half3 n:TEXCOORD1; half4 col:TEXCOORD2; float4 trim:TEXCOORD3;};
            Output Vert(Input v)
            {
                Output o;
                o.world=TransformObjectToWorld(v.p);
                o.pos=TransformWorldToHClip(o.world);
                o.n=TransformObjectToWorldNormal(v.n);
                o.col=half4(pow(abs(v.col.rgb),2.2),v.col.a);
                o.trim=v.trim;
                return o;
            }
            half4 Frag(Output i):SV_Target
            {
                half3 n=normalize(i.n);
                half3 v=GetWorldSpaceNormalizeViewDir(i.world);
                n*=dot(n,v)<-.36?-1:1;
                Light sun=GetMainLight(TransformWorldToShadowCoord(i.world));
                half m=i.col.a,r=i.trim.z;
                half3 base=i.col.rgb;
                half4 pattern=SAMPLE_TEXTURE2D(_Fibres,sampler_Fibres,i.trim.xy*float2(2,1))-.5;
                half cloth=(1-m)*smoothstep(.38,.75,r)*(1-smoothstep(.12,.54,base.r));
                base*=1+cloth*(.43*pattern.b+.18*pattern.r)+m*(.21*pattern.g+.19*pattern.r);
                r=saturate(r+pattern.b*(m*.22+cloth*.19));
                half d=smoothstep(-.56,.93,dot(n,sun.direction));
                half3 key=min(sun.color,half3(1.45,1.45,1.45))*lerp(.44,1.,sun.shadowAttenuation);
                half wrap=saturate(dot(n,normalize(v+half3(-.55,.67,0))));
                half3 light=half3(.257,.251,.297)+.18*SampleSH(n)+key*(.69*d)+half3(.32,.29,.266)*wrap;
                #ifdef _ADDITIONAL_LIGHTS
                uint count=GetAdditionalLightsCount();
                for(uint j=0;j<count;j++)
                {
                    Light l=GetAdditionalLight(j,i.world);
                    light+=l.color*(saturate(dot(n,l.direction)*.72+.28)*l.distanceAttenuation*.62);
                }
                #endif
                half3 reflection=reflect(-v,n);
                half sky=smoothstep(-.2,.35,reflection.y);
                half spec=pow(saturate(dot(n,normalize(sun.direction+v))),lerp(158.,12.,r));
                half3 color=base*light*(1-m*.35)+base*m*(.21+sky*.53);
                color+=lerp(half3(.056,.047,.042),base*.93,m)*spec*key;
                half rim=pow(1-saturate(dot(n,v)),3);
                color+=half3(.23,.38,.53)*rim*(.28+.52*m)*saturate(.58+n.y);
                half gild=pow(saturate(dot(n,normalize(v+half3(-.32,.56,.21)))),32);
                color+=(.09+.49*base)*m*(gild*.73+pow(saturate(sky*(1-sky)*4),5)*.34);
                return half4(color+base*i.trim.w*_Pulse,1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
    }
}
