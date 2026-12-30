using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntMotion
    {
        MeshRenderer waking,eyes;
        MeshFilter night;
        internal int RestLook {get;private set;}=-1;

        // Keep the original head joint, hair colours and costume LOD untouched.
        // Only the render surface changes when the brim would hit the cushion.
        void CloseEyes(int suit)
        {
            if(pose.expedition.Kit)suit=-1;
            bool crew=suit>=StarfallWardrobe.LegacyCount;
            if(crew)pose.Joint("Blink").localScale=new Vector3(1,.055f,1);
            if(suit==RestLook)return;
            if(!night)
            {
                var head=pose.Joint("Head");
                waking=head.GetComponent<MeshRenderer>();
                eyes=pose.Joint("Blink").GetComponent<MeshRenderer>();
                var node=Art.Node("Curls",head);
                night=node.gameObject.AddComponent<MeshFilter>();
                var skin=node.gameObject.AddComponent<MeshRenderer>();
                skin.sharedMaterial=waking.sharedMaterial;
                skin.shadowCastingMode=waking.shadowCastingMode;
                skin.lightProbeUsage=waking.lightProbeUsage;
                skin.reflectionProbeUsage=waking.reflectionProbeUsage;
            }
            bool swap=suit>=0 && !crew;
            if(swap)
            {
                string name=suit switch {0=>"Aegis",1=>"Kestrel",2=>"Solstice",3=>"Reef",_=>"Rivet"};
                var face=Art.Find(Art.Prefab("Quarters/Dreams").transform,name+"Asleep");
                night.sharedMesh=face.GetComponent<MeshFilter>().sharedMesh;
            }
            eyes.forceRenderingOff=waking.forceRenderingOff=swap;
            night.gameObject.SetActive(swap);
            RestLook=suit;
        }

        void Recline(Hunter h,float t,float breath)
        {
            var bed=Quaternion.Euler(0,h.yaw,0);
            float sign=Vector3.Dot(h.stand-h.pos,bed*Vector3.right)<0?-1:1;
            float perch=SmoothStep(0,1,t/.315f);
            float pivot=SmoothStep(0,1,InverseLerp(.398f,.837f,t));
            float lift=SmoothStep(0,1,InverseLerp(.265f,.513f,t));
            float lie=SmoothStep(0,1,InverseLerp(.375f,.889f,t));
            bool guest=h.pos.y>100;
            var corner=h.pos+bed*V(sign*.391f,-.152f,guest?-.846f:-.903f);
            var from=h.stand+Vector3.up*.58f;
            var aim=Quaternion.Slerp(Quaternion.Euler(0,h.restYaw,0),
                bed*Quaternion.Euler(-90*lie,sign*90*(1-pivot),sign*6*Sin(PI*lie)),perch);
            var hinge=V(0,Lerp(.58f,.581f,lie),-.08f*lie);
            hips.localPosition=hinge;
            hips.localRotation=Quaternion.identity;
            var place=Vector3.Lerp(Vector3.Lerp(from,corner,perch),h.pos+bed*Quaternion.Euler(-90,0,0)*hinge,pivot);
            pose.root.SetPositionAndRotation(place-aim*hinge,aim);
            float bend=perch-lie;
            float incline=guest && !pose.expedition.Kit?14.62f:17;
            pose.Turn("Spine",15*bend+(incline+breath*.43f)*lie);
            pose.Turn("Head",-9*bend+7*lie,12*lie,2*lie);
            for(int j=-1;j<=1;j+=2)
            {
                bool r=j<0;
                float femur=-87*bend-13*(lift-lie)+(r?5:-3)*lie;
                float knee=89*(perch-lift)+(r?14:32)*lie;
                pose.Turn(r?"LegR":"LegL",femur,0,j*5*bend);
                pose.Turn(r?"KneeR":"KneeL",knee);
                pose.Turn(r?"FootR":"FootL",-5*bend-(r?19:29)*lie);
                pose.Turn(r?"CoatR":"CoatL",femur*.97f,0,j*6*bend);
                pose.Turn(r?"ArmR":"ArmL",14*bend-(r?11:13)*lie,-j*16*lie,j*12*bend+(r?-6:3)*lie);
                pose.Turn(r?"ElbowR":"ElbowL",-31*bend-(r?73:56)*lie,j*(r?-17:-14)*lie);
                pose.Turn(r?"HandR":"HandL",(r?31:24)*lie,(r?-25:21)*lie,j*(r?-21:-25)*lie);
            }
            CloseEyes(t>.397f?h.appearance:-1);
            float roll=SmoothStep(0,1,InverseLerp(.689f,1,t));
            if(quilt.gameObject.activeSelf!=(roll>0))quilt.gameObject.SetActive(roll>0);
            if(roll>0)
            {
                quilt.localScale=V(1,(pose.expedition.Kit?1.068f:1.036f)+.003f*breath,roll);
                quilt.SetPositionAndRotation(h.pos+bed*V(0,-.924f,.1f-roll*.946f),bed);
            }
        }
    }
}
