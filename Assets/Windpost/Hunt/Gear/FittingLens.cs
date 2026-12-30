using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        // A pack panel covers the left 943 reference pixels. Fit both faces on
        // the other side, allowing for perspective at the edge of the lens.
        Vector3 smithSeat,smithEye;
        float smithAspect,smithFov;
        Quaternion smithAim;

        void WorkLens(Vector3 hero)
        {
            if((hero-smithSeat).sqrMagnitude>.001f || Abs(smithAspect-Eye.aspect)>.0001f)
                FrameAnvil(hero);
            Eye.fieldOfView=smithFov;
            Eye.transform.SetPositionAndRotation(smithEye,smithAim);
            LightGarment((hero+HuntKeep.SmithFace)*.5f,smithEye);
            Shader.SetGlobalVector(subjectId,Vector4.zero);
        }

        void FrameAnvil(Vector3 hero)
        {
            smithAspect=Eye.aspect;
            smithSeat=hero;
            var smith=HuntKeep.SmithFace-Vector3.up*.29f;
            float width=Max(1440,860*smithAspect);
            float panel=977/width;
            var target=Vector3.Lerp(hero,smith,.48f);
            var face=HuntKeep.WorkAngle(hero);
            var hand=hero+Quaternion.Euler(0,face,0)*new Vector3(0,.07f,.35f);
            float best=float.NegativeInfinity;
            const int walls=~((1<<8)|(1<<4));
            for(int k=0;k<36;k++)
            {
                float angle=k*20;
                var aim=Quaternion.Euler(k<18?16:28,angle,0);
                var dir=aim*Vector3.back;
                float reach=5.12f;
                if(Physics.SphereCast(target,.158f,dir,out var hit,reach+.136f,walls,QueryTriggerInteraction.Ignore))
                    reach=Max(.32f,hit.distance-.127f);
                if(reach<1.3f && best>-100)continue;
                var from=target+dir*reach;
                var inverse=Quaternion.Inverse(aim);
                var a=inverse*(hero-from);
                var b=inverse*(smith-from);
                var p=inverse*(hand-from);
                if(a.z<=.12f || b.z<=.12f || p.z<=.12f)continue;
                float low=Min(Atan2(a.x-.395f,a.z),Atan2(b.x-.393f,b.z),Atan2(p.x-.144f,p.z));
                float high=Max(Atan2(a.x+.395f,a.z),Atan2(b.x+.393f,b.z),Atan2(p.x+.144f,p.z));
                float facing=Cos((face-angle-180)*Deg2Rad);
                float contact=Vector3.Dot((from-hero).normalized,(hand-hero).normalized);
                float cost=(Physics.Linecast(from,hero+Vector3.up*.32f,walls,QueryTriggerInteraction.Ignore)?4:0)+
                    (Physics.Linecast(from,HuntKeep.SmithFace+Vector3.up*.193f,walls,QueryTriggerInteraction.Ignore)?3:0)+
                    (Physics.Linecast(from,hand,walls,QueryTriggerInteraction.Ignore)?2:0);
                float gap=Abs(Atan2(a.x,a.z)-Atan2(b.x,b.z));
                float span=Min(1.17f,Min(a.z,b.z)*gap);
                for(int field=38;field<=70;field+=4)
                {
                    float v=Tan(field*.5f*Deg2Rad),u=v*smithAspect;
                    float left=Atan((2*panel-1)*u)-low,right=Atan(.969f*u)-high;
                    float offset=(left+right)*.5f;
                    float forward=Min(a.z*Cos(offset)-a.x*Sin(offset),b.z*Cos(offset)-b.x*Sin(offset));
                    float clearance=v*forward;
                    float score=span+facing*.19f+contact*.18f+dir.z*.29f-
                        Abs(a.z-b.z)*.23f-Abs(clearance-1.626f)*.32f-
                        Max(0,1.242f-clearance)*2.8f-Max(0,left-right)*24-cost;
                    if(score<=best)continue;
                    best=score;
                    smithEye=from;smithFov=field;
                    smithAim=aim*Quaternion.Euler(0,-offset*Rad2Deg,0);
                }
            }
            if(float.IsNegativeInfinity(best))
            {
                smithFov=57;
                smithEye=hero+Vector3.up*1.654f+Vector3.left*.836f;
                smithAim=Quaternion.LookRotation(target-smithEye)*Quaternion.Euler(0,-27,0);
            }
        }

        void LightGarment(Vector3 target,Vector3 from)
        {
            Shader.SetGlobalVector(subjectId,new Vector4(target.x,target.y,target.z,1.74f));
            if(!inspection)inspection=KeepKit.Lamp(Root,Vector3.zero,new Color(1,.829f,.614f),1.62f,3.51f);
            inspection.transform.position=target+(from-target).normalized*1.33f+Vector3.up*.529f;
            inspection.intensity=Lerp(.694f,2.61f,bay.lighting.Night);
            inspection.enabled=true;
        }
    }
}
