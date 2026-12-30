Shader "Windpost/Lake"
{
    Properties
    {
        _Detail("Ripples",2D)="gray"{}
        [HideInInspector] _ShelfSea ("Tidal shelf",Float)=0
    }
    SubShader
    {
        Tags { "Queue"="Transparent-98" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "Water"
            Tags { "LightMode"="UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            Cull Off ZWrite Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_MEDIUM
            #include "LakeLight.hlsl"
            TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
            TEXTURE2D(_LandMap); SAMPLER(sampler_LandMap);
            TEXTURE2D(_IslandMap);
            TEXTURE2D(_BayReflection); SAMPLER(sampler_BayReflection);
            float4x4 _BayReflectionVP;
            float _MirrorEnabled, _FieldSpan, _ShelfSea;
            float4 _Disturbance;
            struct Vary {float4 clip:SV_POSITION;float3 ws:TEXCOORD0;float level:TEXCOORD1;float2 flow:TEXCOORD2;};
            Vary Vert(float4 positionOS:POSITION,float2 flow:TEXCOORD1)
            {
                Vary v;
                float3 p=TransformObjectToWorld(positionOS.xyz);
                v.level=_ShelfSea>.5?p.y:positionOS.y;
                v.flow=flow;
                float t=_BayClimate.w;
                p.y+=sin(t*1.2+p.x*.93+p.z*1.3)*.019+cos(p.x*.65-p.z*1.54+t*1.72)*.014;
                v.clip=TransformWorldToHClip(p);
                v.ws=p;
                return v;
            }
            half4 Frag(Vary v):SV_Target
            {
                float3 p=v.ws;
                float t=_BayClimate.w;
                half3 view=SafeNormalize(GetCameraPositionWS()-p);
                float2 q=p.xz;
                float speed=smoothstep(.045,.57,length(v.flow));
                float2 uv=q*float2(.082,.18);
                float4 w1=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,uv+float2(.021,.048)*t);
                float4 w2=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,uv*1.94-float2(.043,.062)*t+.016*w1.rg);
                float4 w3=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,q*.069+float2(.008*t,.033*t));
                float4 data=SAMPLE_TEXTURE2D(_LandMap,sampler_LandMap,q/_FieldSpan+.5);
                bool wake=_ShelfSea>.5 && _IslandSpan>0. && max(abs(q.x),abs(q.y))>42.;
                if(wake)data=SAMPLE_TEXTURE2D(_IslandMap,sampler_LandMap,q/max(1.,_IslandSpan)+.5);
                float depth=max(0.,4.+v.level-data.r*16.);
                float dist=distance(GetCameraPositionWS(),p);
                float atten=1.-smoothstep(22.,123.,dist);
                float2 normals=(w1.ra+w2.ra-1.)*.081;
                if(_ShelfSea>.5 && _HuntWind.w>.001)
                {
                    float streak=sin(dot(q,_HuntWind.xy)*5.4-t*4.25+w1.g*3.);
                    normals+=_HuntWind.xy*streak*(.0058+.017*_BayClimate.z);
                    normals+=_BayClimate.z*.023*(w3.ba-.5);
                }
                normals.y+=.056*sin(q.x*2.4+t*.87+q.y*3.49+w1.r*3.);
                normals*=.25+.75*atten;
                float age=max(0.,t-_Disturbance.z);
                float radius=distance(_Disturbance.xy,q);
                float ring=(radius-age*1.42);
                float ripple=sin(ring*23.)*saturate(1.-abs(ring)*1.86)*saturate(1.-.52*age)*_Disturbance.w;
                normals+=.18*ripple*(q-_Disturbance.xy)/max(.04,radius);
                half3 n=normalize(half3(normals.x,1,normals.y));
                float rim=pow(1.-saturate(dot(view,n)),3.8);
                float wetness=smoothstep(.08,2.84,depth);
                half3 dye=lerp(half3(.088,.545,.463),half3(.015,.236,.318),wetness);
                dye=lerp(dye,half3(.071,.258,.394),smoothstep(19.,63.,length(q))*(wake?wetness:1.));
                SunSample sun=Sunshine(p);
                float strength=pow(saturate(dot(n,normalize(view+sun.direction))),183.);
                float sparkle=smoothstep(.71,.89,w1.r*.46+w2.r*.39+.16*w2.b);
                float3 reflected=lerp(_BayHaze.rgb,_BayZenith.rgb,saturate(view.y*1.45));
                float4 screen=mul(_BayReflectionVP,float4(p,1));
                if(_MirrorEnabled>.5)
                {
                    float2 coords=screen.xy/max(.001,screen.w)*.5+.5;
                    #if UNITY_UV_STARTS_AT_TOP
                    coords.y=1.-coords.y;
                    #endif
                    float2 sampleUV=coords+normals*.182;
                    half3 scene=SAMPLE_TEXTURE2D(_BayReflection,sampler_BayReflection,saturate(sampleUV)).rgb;
                    float2 edge=smoothstep(.0,.025,min(coords,1.-coords));
                    reflected=lerp(reflected,scene,edge.x*edge.y);
                }
                float ringPhase=depth*.94+w3.r*.34-.1*sin(t*1.8+w3.g*4.1);
                float foam=(1-smoothstep(.08,.34,ringPhase))*.89;
                foam+=.72*(1.-smoothstep(.0,.067,abs(ringPhase-(.51+.16*sin(t*1.22+w3.r*3.1)))));
                foam*=smoothstep(.04,.64,w2.r*.65+w1.b*.45);
                if(speed>.001)
                {
                    float phase=frac(t*.74);
                    float2 pull=v.flow*.31;
                    float2 eddies=q*.29+w1.rb*.077;
                    float a=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,eddies-pull*phase).a;
                    float b=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,eddies-pull*frac(phase+.5)).a;
                    float churn=lerp(a,b,abs(phase*2.-1.));
                    foam+=speed*smoothstep(.42,.74,churn)*smoothstep(.11,.75,w2.g)*.68;
                }
                half3 water=dye*(.8+.23*w1.r+.17*w2.r)*(.45*sun.shadow+.55)*lerp(1.,.15,_BayClimate.x);
                water=lerp(water,reflected,saturate(.24+rim*.91+.024*w1.g));
                water=lerp(water,_BaySky.rgb*1.78,saturate(foam));
                water+=sun.color*sun.shadow*(.9*sparkle+2.*strength)*atten;
                water+=Lanterns(p,n)*.14;
                float alpha=saturate(.27+.53*wetness+.85*rim+foam+sparkle+.52*strength);
                float boundary=max(abs(q.x),abs(q.y))*2./_FieldSpan;
                alpha=lerp(alpha,1.,_ShelfSea*smoothstep(.802,.988,boundary)*(wake?smoothstep(1.37,2.34,depth):1.));
                return half4(Aerial(water,p),alpha);
            }
            ENDHLSL
        }
    }
}
