Shader "Windpost/Enamel"
{
    Properties
    {
        _Detail ("Grain", 2D) = "gray" {}
        _rough_wood ("Oak",2D) = "gray" {}
        _sakura_bark ("Bark",2D) = "gray" {}
        _mossy_rock ("Stone",2D) = "gray" {}
        _rough_plaster_03 ("Limewash",2D) = "gray" {}
        _Pigment ("Roof glaze", Vector) = (1,1,1,0)
        _Tint ("Tint", Vector) = (1,1,1,0)
        _Lacquer ("Shipyard paint", Vector) = (0,0,0,0)
        _Ghost ("Guide", Vector) = (0,0,0,0)
        [HideInInspector] _Hunter ("Hunter",Float) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull Off
        HLSLINCLUDE
        #include "LakeLight.hlsl"
        TEXTURE2D(_Detail);
        SAMPLER(sampler_Detail);
        TEXTURE2D(_rough_wood);
        TEXTURE2D(_sakura_bark);
        TEXTURE2D(_mossy_rock);
        TEXTURE2D(_rough_plaster_03);
        CBUFFER_START(UnityPerMaterial)
            float4 _Pigment;
            float4 _Tint;
            float4 _Lacquer;
            float4 _Ghost;
            float _Hunter;
        CBUFFER_END
        float _ModelClay;
        float4 _HuntSubject;
        struct VertexData
        {
            float4 positionOS : POSITION;
            half3 normalOS : NORMAL;
            half4 color : COLOR;
            float4 uv : TEXCOORD0;
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        float4 _QuayHunterA, _QuayHunterB;
        float2 PassingFoot(float3 p,float4 actor,float h)
        {
            float3 offset=p-actor.xyz;
            float influence=saturate(1.-dot(offset,offset)*1.28);
            return offset.xz*influence*influence*actor.w*saturate(h*3.1)*.67;
        }
        float3 Place(VertexData v, int category)
        {
            float3 p = TransformObjectToWorld(v.positionOS.xyz);
            if (category>=20 && category<=26)
            {
                float s = _BayClimate.w;
                float h = max(v.positionOS.y,0);
                float w = sin(dot(p.xz,float2(.73,.47))+s*1.56)+.34*sin(p.z*3.1-s*2.52+p.y*1.31);
                float gain = lerp(.023,.067,step(2.,h))*saturate(h*2.85);
                if(category==24) gain=.084*saturate(h*3.3);
                if(category==24 || category==22 || category==25)
                    p.xz+=PassingFoot(p,_QuayHunterA,h)+PassingFoot(p,_QuayHunterB,h);
                p.xz += gain*w*lerp(float2(.97,.36)*_BayWeather.z,_HuntWind.xy,_HuntWind.w);
                p.y += gain*.28*sin(p.x*2.7+s*2.4);
            }
            return p;
        }
        int Surface(half4 c) { return int(floor(c.a*255.+.5)); }
        ENDHLSL
        Pass
        {
            Name "Main"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_MEDIUM
            struct Interpolator
            {
                float4 positionCS : SV_POSITION;
                float3 pos : TEXCOORD0;
                half3 normal : TEXCOORD1;
                half4 paint : TEXCOORD2;
                float4 fibre : TEXCOORD3;
                float3 local : TEXCOORD4;
                nointerpolation int id : TEXCOORD5;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            Interpolator Vert(VertexData v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                Interpolator o;
                UNITY_TRANSFER_INSTANCE_ID(v,o);
                o.id=Surface(v.color);
                o.pos=Place(v,o.id);
                o.local=v.positionOS.xyz;
                o.positionCS=TransformWorldToHClip(o.pos);
                o.normal=TransformObjectToWorldNormal(v.normalOS);
                o.fibre=v.uv;
                half3 dye=SRGBToLinear(v.color.rgb);
                half brightness=dot(dye,half3(.24,.68,.08));
                float season=_BayClimate.y;
                if(o.id==7)
                    dye=lerp(dye,_Pigment.rgb*clamp(brightness*4.35,.5,1.54),_Pigment.a);
                if(_Lacquer.a>0.)
                {
                    half mask=(o.id==3 || o.id==7 || o.id==15)?1.:(o.id==1?.39:(o.id==6?.24:0.));
                    dye=lerp(dye,_Lacquer.rgb*clamp(brightness*4.4,.3,1.6),mask*_Lacquer.a);
                }
                if(o.id==22)
                {
                    if(season>.5) dye=half3(.31,.56,.085)*(.51+brightness*.6);
                    if(season>1.5) dye=half3(.99,.256,.041)*(.42+brightness*.8);
                    if(season>2.5) dye=half3(.78,.87,.98)*(.68+brightness*.45);
                }
                else if(o.id>=20 && o.id<=27)
                {
                    if(season>1.5 && o.id!=21 && o.id!=23)
                    {
                        half3 fallColor=lerp(half3(.91,.24,.033),half3(.97,.62,.06),v.uv.w);
                        dye=lerp(dye,fallColor*(.17+brightness*1.88),.87);
                    }
                    if(season>2.5)
                        dye=lerp(dye,half3(.26,.35,.42)*(.62+brightness),.68);
                }
                o.paint=half4(dye*_Tint.rgb,v.uv.z);
                return o;
            }

            half4 Frag(Interpolator v, FRONT_FACE_TYPE face : FRONT_FACE_SEMANTIC) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(v);
                int id = v.id;
                float3 p = v.pos;
                if (_HuntSubject.w>0. && _Hunter<.5 && _Ghost.w<.01)
                {
                    float3 axis=_HuntSubject.xyz-GetCameraPositionWS();
                    float3 offset=p-GetCameraPositionWS();
                    clip(dot(offset,offset)-.187);
                    float arm=max(.01,dot(axis,axis));
                    float t=dot(offset,axis)/arm;
                    if(t>0. && t<.924 && (1.-t)*(1.-t)*arm>.20)
                    {
                        float3 q=offset-t*axis;
                        float radius=.078+t*_HuntSubject.w;
                        float side=dot(q,UNITY_MATRIX_V[0].xyz);
                        float outer=(dot(q,q)+side*side*2.25)/(radius*radius);
                        float threshold=frac(52.982*frac(dot(floor(v.positionCS.xy),float2(.06711,.00584))));
                        clip(outer-.65-threshold*.55);
                    }
                }
                half3 n = normalize(v.normal)*IS_FRONT_VFACE(face,1.,-1.);
                half3 view = SafeNormalize(GetCameraPositionWS()-p);
                float range = distance(GetCameraPositionWS(),p);
                float2 uv = v.local.xz+v.local.y*float2(.38,.87)+v.fibre.w*7.4;
                float2 woodUV = v.fibre.xy*float2(.73,1.21)+v.fibre.w*13.;
                half4 baseMap=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,uv*.62);
                half4 wood=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,woodUV);
                half4 fine=SAMPLE_TEXTURE2D(_Detail,sampler_Detail,uv*2.63);
                half3 base = v.paint.rgb;
                if(id==22 || id==23) base *= .79;
                half ao = v.paint.a;
                float relief = 0;
                half smoothness=.11;
                half metal=0, sss=0, leaf=0;
                if(id>=1 && id<=3)
                {
                    float3 timber=SAMPLE_TEXTURE2D(_rough_wood,sampler_Detail,woodUV.yx*.96).rgb;
                    if(id==2)
                        timber=SAMPLE_TEXTURE2D(_sakura_bark,sampler_Detail,v.local.xy*.69+v.local.zz*float2(.68,.19)).rgb;
                    half detail = clamp(dot(timber,half3(1.81,4.71,.75)),.21,1.96);
                    half grain = wood.g;
                    half strength=(id==3?.36:(id==2?.72:.65));
                    base *= lerp(1.,detail,strength)*(.93+grain*.23);
                    base *= 1.+(baseMap.r-.5)*.32;
                    relief = ((grain*.56+fine.b*.17)*.008+detail*.0035)*strength;
                    smoothness=id==3?.34:.14;
                }
                else if(id>=4 && id<=8)
                {
                    float2 faced=v.local.xy+v.local.z*float2(.783,.493);
                    float flecks=baseMap.r*.5+fine.r*.4+fine.b*.1;
                    half3 plaster=SAMPLE_TEXTURE2D(_rough_plaster_03,sampler_Detail,faced*.56).rgb;
                    half detail = clamp(dot(plaster,half3(1.02,2.72,.45)),.26,2.);
                    if (id==6)
                    {
                        half3 rock = SAMPLE_TEXTURE2D(_mossy_rock,sampler_Detail,faced*.49).rgb;
                        detail = clamp(dot(rock,half3(1.31,4.26,.71)),.25,1.94);
                        float hall=_HuntWind.w*step(419.67,p.y)*step(p.y,446.);
                        detail=lerp(detail,detail*.57+.43,hall);
                        base *= lerp(1.,rock*half3(5.6,6.4,8.3),.31-.207*hall);
                        float cover = smoothstep(.65,.82,baseMap.r*.59+fine.r*.12+n.y*.25);
                        base = lerp(base,base*half3(.59,1.07,.47),cover*(.8-.784*hall));
                        if(hall>.5)
                        {
                            float tracks=1.-smoothstep(.22,1.41,abs(p.x)-1.6+.35*fine.r);
                            smoothness+=tracks*.112*saturate(n.y);
                            base*=half3(.862,.923,1.03)*(.94+tracks*.068);
                        }
                    }
                    base *= (1.+(flecks-.55)*.35)*lerp(1., detail,(id==4?.52:.41));
                    relief=(flecks*.36+detail*.61+baseMap.a*.17)*(id==6?.0125:.0072);
                    smoothness+=id==7?.13:-.02;
                }
                else if(id==9 || id==10 || id==11)
                {
                    base *= .82 + baseMap.r*.34;
                    smoothness = .62+fine.r*.19;
                    metal = id==11?.1:.86;
                    relief = (baseMap.r+fine.b*.32)*.0022;
                }
                else if(id==12 || id==13 || id==14)
                {
                    smoothness=.78;
                }
                else if(id==15 || id==16 || id==17 || id==18)
                {
                    base *= .90+wood.g*.12+fine.b*.09;
                    relief = (fine.b*.36+wood.g*.44)*.0026;
                    smoothness = id==16?.41:.16;
                    sss = (id==17 || id==18) ? .09 : .035;
                }
                else if(id==19)
                {
                    sss=.27;
                    smoothness=.27;
                }
                else if(id>=20 && id<=27)
                {
                    leaf = 1;
                    sss = (id==22 || id==23) ? .46 : .31;
                    n = normalize(n+half3(0,.48,0));
                    base *= .85+baseMap.r*.27+v.fibre.w*.05;
                    ao *= lerp(.68,1.,saturate(v.local.y*.31+.33));
                }
                n = Micro(p,n,relief*(1.-_ModelClay)*(1.-smoothstep(10.,33.,range)));
                if(_HuntWind.z>.001 && p.y<31 && (id<=10 || leaf>.0) && _ModelClay<.5)
                {
                    half gloss=_HuntWind.z*smoothstep(.17,.84,n.y+.31*baseMap.g)*(.53+.36*fine.r);
                    base*=lerp(1.,.76,gloss);
                    smoothness=lerp(smoothness,.84,gloss);
                }
                if(_BayClimate.y>2.5 && (id<=11 || id>=20) && id!=28)
                {
                    half chance = saturate(n.y+baseMap.r*.57-.22+leaf*.29);
                    half cap = smoothstep(.57,.8,chance);
                    base = lerp(base,half3(.73,.84,.94)*(.91+fine.r*.2),cap);
                    smoothness=lerp(smoothness,.26,cap);
                    metal *= 1.-cap;
                }
                SunSample sun = Sunshine(p);
                float cosine=dot(n,sun.direction);
                half light=saturate((cosine+sss)/(1.+sss));
                half reflectance=saturate(dot(view,n));
                half rim=pow(1.-reflectance,3.);
                half3 bounce=SkyBounce(n)*ao;
                if(id>=15 && id<=19)bounce*=1.27;
                if(id==27)base*=.6+baseMap.r*.38;
                if (_ModelClay>.5)
                {
                    base=half3(.77,.689,.54);
                    metal=0;
                    smoothness=.19;
                    sss=.06;
                }
                half3 direct=sun.color*(.085+sun.shadow*.915)*light;
                half3 halfVector=SafeNormalize(sun.direction+view);
                half shine=pow(saturate(dot(n,halfVector)),exp2(3.8+smoothness*5.8));
                half3 spec=lerp(half3(.07,.065,.055),base*(.9+smoothness),metal);
                half3 col=base*(bounce+(direct+Lanterns(p,n))*lerp(.7,1.,ao))*(1.-metal*.21);
                col += spec*shine*sun.shadow*sun.color*(.25+smoothness*2.8)*saturate(cosine*6.);
                col += (base*.58+half3(.15,.19,.25))*(metal*.82+smoothness*.4)*(.06+rim*.68)*_BaySky.rgb;
                col += base*sss*sun.color*sun.shadow*saturate(-cosine+.14)*.84;
                col += base*rim*sss*(.18+sun.shadow*.33);
                if(id==12 && _ModelClay<.5)
                {
                    half3 refl=reflect(-view,n);
                    half k=saturate(refl.y*.83+.35);
                    half reflection=pow(saturate(dot(refl,normalize(float3(-.4,.27,.56)))),6.);
                    half3 pane=lerp(half3(.022,.044,.056),max(_BayHaze.rgb,half3(.39,.57,.68))*.47,k);
                    pane += half3(.092,.15,.18)*reflection;
                    col=lerp(col,pane,.55+.32*rim);
                    if (p.y>350. && p.y<500.)
                        col+=lerp(half3(1.53,1.48,1.27),half3(.13,.22,.36),_BayClimate.x);
                    else
                        col+=half3(2.9,1.04,.22)*_BayClimate.x*(.46+v.fibre.w*.58+.21*baseMap.r);
                }
                if(id==13 && _ModelClay<.5) col+=half3(3.9,1.84,.63)*(.21+_BayClimate.x)*(.54+.69*base);
                if(id==14 && _ModelClay<.5) col+=max(base-.43,0.)*.68;
                if(id==28) col=lerp(col,_BayHaze.rgb*.62,rim+.06);
                if(_Ghost.a>.01)
                {
                    float wave = smoothstep(.74,1.,cos(p.y*17.-_BayClimate.w*3.));
                    col=lerp(col,_Ghost.rgb,_Ghost.a*(.24+.59*rim+.21*wave)) + _Ghost.rgb*.14;
                }
                return half4(Aerial(col,p),1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On
            ColorMask 0
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Shade
            #pragma fragment Blank
            #pragma multi_compile_instancing
            float3 _LightDirection;
            float4 Shade(VertexData v) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(v);
                float3 p = Place(v,Surface(v.color));
                float3 n=TransformObjectToWorldNormal(v.normalOS);
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(p,n,_LightDirection)));
            }
            half4 Blank():SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            ZWrite On
            ColorMask R
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Depth
            #pragma fragment Blank
            #pragma multi_compile_instancing
            float4 Depth(VertexData v) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(v);
                return TransformWorldToHClip(Place(v,Surface(v.color)));
            }
            half4 Blank():SV_Target { return 0; }
            ENDHLSL
        }
    }
}
