using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.KeepKit;

namespace Windpost
{
    sealed partial class HuntMotion
    {
        void KeepWatch(Hunter h,HuntState state,float t)
        {
            var k=state.keep.watch;
            if(h.rest==Resting.Scope)
            {
                hips.localPosition=V(0,.58f,0);
                hips.localRotation=Quaternion.identity;
                pose.Turn("Head",Clamp(k.Inclination*.593f,-5,19));
                pose.Turn("Spine",4.29f);
                pose.Turn("Scarf",15,Sin(4*t)*9);
                return;
            }
            float phase=SmoothStep(0,1,InverseLerp(HuntKeep.WindUp,HuntKeep.WindDown,t-h.restedAt));
            float swing=Sin(4*PI*phase);
            hips.localPosition=V(0,.579f,.009f);
            hips.localRotation=Quaternion.Euler(0,-4*swing,0);
            pose.Turn("Head",3,-14*swing,-6*swing);
            pose.Turn("Spine",11+3*Sin(phase*PI),5*swing,-1.8f*swing);
            pose.Turn("Scarf",16+3*swing,8*swing);
        }

        void WatchHands(HuntGame game,int seat)
        {
            var h=game.State.players[seat];
            var arms=game.Combat.Stance(seat);
            var keep=game.Keep;
            Vector3 Local(Vector3 point)=>pose.root.InverseTransformPoint(point);
            if(h.rest==Resting.Scope)
            {
                var axis=Quaternion.Euler(game.State.keep.watch.Inclination,0,0)*Vector3.up;
                arms.Primary.Reach(Local(keep.GlassGrip(true)),axis);
                arms.SupportHand.Reach(Local(keep.GlassGrip(false)),axis);
            }
            else
            {
                float age=game.State.time-h.restedAt;
                float grip=SmoothStep(0,1,Min(InverseLerp(0,.221f,age),InverseLerp(HuntKeep.ResumeAt,2.56f,age)));
                arms.Primary.Reach(Local(keep.ShaftGrip),Vector3.forward,false,grip,180-keep.Driver);
                arms.SupportHand.Reach(Local(keep.Brace),Vector3.up,false,grip);
            }
        }
    }
}
