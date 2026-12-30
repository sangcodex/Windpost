Shader "Windpost/Meadow"
{
    Properties
    {
        _Detail("Fibres", 2D)="gray"{}
        _grass_ground("Loam",2D)="gray"{}
        _gravelly_sand("Beach",2D)="gray"{}
        _grass_path_2("Road",2D)="gray"{}
        _dry_river_pebbles("Stream",2D)="gray"{}
        _mossy_cobblestone("Cobbles",2D)="gray"{}
        _mossy_rock("Rock",2D)="gray"{}
    }
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque"}
        Pass
        {
            Name "Main"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_MEDIUM
            #include "LakeLight.hlsl"
            TEXTURE2D(_LandMap); SAMPLER(sampler_LandMap);
            TEXTURE2D(_IslandMap);
            TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
            TEXTURE2D(_grass_ground); TEXTURE2D(_gravelly_sand);
            TEXTURE2D(_grass_path_2); TEXTURE2D(_dry_river_pebbles); TEXTURE2D(_mossy_cobblestone);
            TEXTURE2D(_mossy_rock);
            float _FieldSpan;
            struct Input {float4 vertex:POSITION; half3 normal:NORMAL;};
            struct Vary {float4 clip:SV_POSITION; float3 ws:TEXCOORD0; half3 n:TEXCOORD1;};
            Vary Vert(Input a)
            {
                Vary v;
                v.ws=TransformObjectToWorld(a.vertex.xyz);
                v.clip=TransformWorldToHClip(v.ws);
                v.n=TransformObjectToWorldNormal(a.normal);
                return v;
            }

            half4 Frag(Vary v) : SV_Target
            {
                float3 p=v.ws;
                float2 uv=p.xz;
                half3 n=normalize(v.n);
                half4 a=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,uv*.041);
                half4 b=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,uv*.35);
                half4 data=SAMPLE_TEXTURE2D(_LandMap,sampler_LandMap,(uv+(b.rg-.5)*.18)/_FieldSpan+.5);
                if (_IslandSpan>0. && max(abs(uv.x),abs(uv.y))>42.)
                    data=SAMPLE_TEXTURE2D(_IslandMap,sampler_LandMap,(uv+(b.rg-.5)*.18)/max(_IslandSpan,1.)+.5);
                half3 straw=SAMPLE_TEXTURE2D(_grass_ground,sampler_Detail,uv*.41).rgb;
                half3 sand=SAMPLE_TEXTURE2D(_gravelly_sand,sampler_Detail,uv*.32).rgb;
                half3 dirt=SAMPLE_TEXTURE2D(_grass_path_2,sampler_Detail,uv*.57).rgb;
                half3 cobble=SAMPLE_TEXTURE2D(_mossy_cobblestone,sampler_Detail,uv*.4).rgb;
                half3 axes=n*n;
                axes=axes*axes;
                axes/=max(.001h,axes.x+axes.y+axes.z);
                half3 rock=SAMPLE_TEXTURE2D(_mossy_rock,sampler_Detail,p.xz*.29).rgb*axes.y
                    +SAMPLE_TEXTURE2D(_mossy_rock,sampler_Detail,p.zy*.29).rgb*axes.x
                    +SAMPLE_TEXTURE2D(_mossy_rock,sampler_Detail,p.xy*.29).rgb*axes.z;
                half3 pebbles=SAMPLE_TEXTURE2D(_dry_river_pebbles,sampler_Detail,uv*.57).rgb;
                float season=_BayClimate.y;
                half variation=saturate(.73*a.r+.38*b.r-.07);
                half3 grass=lerp(half3(.071,.214,.026),half3(.47,.646,.122),variation);
                if (season>.5) grass=lerp(half3(.035,.185,.053),half3(.38,.545,.071),variation);
                if (season>1.5) grass=lerp(half3(.209,.139,.041),half3(.73,.55,.14),variation);
                if (season>2.5) grass=lerp(half3(.59,.727,.82),half3(.95,.968,1),variation);
                grass *= clamp(.71+straw*half3(1.94,2.6,5.9),.63,1.42);
                grass *= .85+.24*b.r+.085*b.b;
                half3 bank=lerp(sand*half3(1.87,2.63,2.96),pebbles*half3(1.7,2.07,2.36),saturate(1.-p.y+b.r-.54));
                float slope=smoothstep(.14,.41,1.-n.y+.17*(a.r-.45));
                float greens=smoothstep(.4,.91,p.y+.34*(b.r-.35));
                half3 base=lerp(bank,grass,greens);
                half3 cliff=rock*half3(1.68,1.54,1.86);
                if(season>2.5)cliff=lerp(cliff,grass,smoothstep(.38,.85,n.y));
                base=lerp(base,cliff,slope);
                half route=smoothstep(.23,.77,data.g+b.r*.29-.148);
                half paved=smoothstep(.24,.72,data.a);
                half3 road=lerp(dirt*half3(1.73,1.38,1.27),cobble*half3(1.91,1.83,2.02),paved);
                road=lerp(road,half3(.60,.44,.27),.24);
                if(season>2.5) road=lerp(road,grass,saturate(.36+a.r*.49+b.g*.21-.29*route));
                base=lerp(base,road,route);
                half wet=1.-smoothstep(.02,.41,p.y-.09*b.r);
                base*=lerp(1.,.63,wet);
                float damp=lerp(_BayClimate.z,max(.72*_BayClimate.z,_HuntWind.z),_HuntWind.w);
                base*=1.-.17*damp;
                half bump=dot(lerp(lerp(straw,rock,slope),road,route),float3(.22,.72,.06));
                n=Micro(p,n,(bump*.03+b.b*.0014)*(1.-smoothstep(16.,48.,distance(GetCameraPositionWS(),p))));
                SunSample sun=Sunshine(p);
                half lighting=saturate(dot(sun.direction,n)*.87+.13);
                half occlusion=1.-.63*data.b;
                half3 color=base*(SkyBounce(n)*(.86*occlusion)+(sun.color*lighting*(sun.shadow*.89+.11)+Lanterns(p,n))*(1.-.41*data.b));
                half3 view=SafeNormalize(GetCameraPositionWS()-p);
                float glow=pow(saturate(dot(normalize(view+sun.direction),n)),42.);
                color+=sun.color*glow*sun.shadow*(.025+.16*wet+.18*_BayClimate.z);
                if(_HuntWind.z>.001)
                {
                    half patchy=smoothstep(.44,.76,(a.b+b.g)*.5+route*.18);
                    half gloss=_HuntWind.z*patchy*smoothstep(.7,.98,n.y);
                    half fresnel=pow(1.-saturate(dot(view,n)),3.);
                    color=lerp(color,_BayHaze.rgb*.71,gloss*(.045+.32*fresnel));
                    color+=gloss*(glow*sun.color*.27+Lanterns(p,half3(0,1,0))*.148);
                }
                if(p.y<.04)
                {
                    float t=_BayClimate.w;
                    half causticA=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,p.xz*.19+float2(t*.026,.011*t)+a.rg*.026).a;
                    half line2=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,p.xz*.15-float2(t*.019,.021*t)).a;
                    color=lerp(color*half3(.61,1.04,1.25),half3(.016,.196,.195),saturate(-p.y*.64));
                    color+=half3(.17,.37,.35)*(1.-smoothstep(.0,.123,max(causticA,line2)))*sun.shadow*(1.-_BayClimate.x);
                }
                return half4(Aerial(color,p),1);
            }
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
    }
}
