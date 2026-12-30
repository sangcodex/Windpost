Shader "Windpost/DisplayCompass"
{
    Properties
    {
        _Ink("Inkwell", Color)=(.15,.21,.25,1)
    }
    SubShader
    {
        Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Background"}
        Cull Off
        ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Ink;
            CBUFFER_END
            struct Output{float4 pos:SV_POSITION;float3 world:TEXCOORD0;};
            Output Vert(float3 vertex:POSITION)
            {
                Output o;
                o.world=TransformObjectToWorld(vertex);
                o.pos=TransformWorldToHClip(o.world);
                return o;
            }
            float stroke(float d,float w)
            {
                float a=max(.00025,fwidth(d));
                return 1-smoothstep(w,w+a,abs(d));
            }
            half4 Frag(Output i):SV_Target
            {
                float2 uv=(i.pos.xy/_ScaledScreenParams.xy-.5)*float2(1.65,1.);
                float vignette=exp(-dot(uv,uv)*3.9);
                float3 base=_Ink.rgb*(.56+vignette*1.25)+float3(.008,.023,.03)*vignette;
                float3 ray=normalize(i.world-_WorldSpaceCameraPos);
                float2 p=_WorldSpaceCameraPos.xz-ray.xz*(_WorldSpaceCameraPos.y+.003)/min(-.00001,ray.y);
                float r=length(p);
                float theta=atan2(p.y,p.x);
                float a=abs(frac(theta*(48/6.2831853)+.5)-.5);
                float large=1-smoothstep(.04,.08,abs(frac(theta*(8/6.2831853)+.5)-.5));
                float marks=(1-smoothstep(.035,.09,a))*step(.783-.062*large,r)*step(r,.823);
                float ring=stroke(r-.851,.004)+stroke(r-.835,.001)+stroke(r-.70,.001);
                float star=stroke(r-.31-.14*pow(abs(cos(4*theta)),8),.001)*.24;
                float3 gold=float3(.65,.389,.14);
                float3 disc=base*.47+.017+gold*(ring*.56+marks*.52+star)*saturate(.016/max(.001,fwidth(r)));
                float shadow=exp(-dot(p,p)*9.);
                float edge=1-smoothstep(.855,.868,r);
                float3 floorColor=lerp(base,disc,edge)*(1-.71*shadow-.22*exp(-abs(r-.87)*33));
                return half4(lerp(base,floorColor,step(ray.y,0)*step(0,_WorldSpaceCameraPos.y)),1);
            }
            ENDHLSL
        }
    }
}
