#ifndef WINDPOST_LIGHT_INCLUDED
#define WINDPOST_LIGHT_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
float4 _BaySky;
float4 _BayGround;
float4 _BayHaze;
float _IslandSpan;
float4 _BayClimate; // darkness, season, wetness, absolute seconds
float4 _BayWeather; // fog start, density, wind, dusk
float4 _BaySun;
float4 _BayZenith;
float4 _HuntWind; // horizontal gust, lingering surface moisture, expedition enabled

half3 Aerial(half3 col, float3 p)
{
    float3 ray = p-GetCameraPositionWS();
    float dist = max(.01,length(ray));
    float gap = max(0,dist-_BayWeather.x);
    float scatter = 1-exp2(-gap*gap*_BayWeather.y*.000167);
    float farland=_IslandSpan>0.?smoothstep(61.,132.,dist):smoothstep(45.,105.,length(p.xz));
    float veil=farland*exp2(-max(0.,p.y)*.039)*.54;
    scatter=saturate(scatter+veil*(1.-scatter));
    float alignment = pow(saturate(dot(ray/dist,_BaySun.xyz)),4.);
    half3 tint = lerp(_BayHaze.rgb,half3(1,.55,.28),alignment*_BayWeather.w*.45);
    return lerp(col,tint,saturate(scatter*.92));
}

half3 SkyBounce(half3 n)
{
    if (_BaySky.a<.01) return lerp(half3(.33,.27,.22),half3(.72,.83,.94),saturate(n.y*.5+.53));
    return lerp(_BayGround.rgb,_BaySky.rgb,saturate(n.y*.5+.53));
}

struct SunSample
{
    half3 direction;
    half3 color;
    half shadow;
};

SunSample Sunshine(float3 pos)
{
    Light light = GetMainLight(TransformWorldToShadowCoord(pos),true,false);
    SunSample sun;
    sun.direction = light.direction;
    sun.color = light.color;
    sun.shadow = light.shadowAttenuation;
    return sun;
}

half3 Lanterns(float3 pos, half3 normal)
{
    half3 sum = 0;
#if defined(_ADDITIONAL_LIGHTS)
    UNITY_LOOP
    for (uint i=0; i<(uint)GetAdditionalLightsCount(); ++i)
    {
        Light lamp = GetAdditionalLight(i,pos);
        sum += lamp.color * min(1.6,lamp.distanceAttenuation) * saturate(dot(normal,lamp.direction)*.89+.11);
    }
#endif
    return sum;
}

float3 Micro(float3 pos, float3 normal, float height)
{
    float3 du = ddx(pos), dv = ddy(pos);
    float3 lu = cross(dv,normal), lv = cross(normal,du);
    float determinant = dot(du,lu);
    float3 slope = (ddx(height)*lu+ddy(height)*lv)*sign(determinant)/max(abs(determinant),.000001);
    return normalize(normal-clamp(slope,-.31,.31));
}
#endif
