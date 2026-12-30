using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        int faceStep;
        float turnStep;
        float stairDrift;

        // Follow the chord, not a straight boom. The regular target pitch,
        // clearance test and near-wall zoom remain active on both landings.
        void StairCamera(float dt,ref Vector3 target,ref float bearing,ref float angle)
        {
            bool riding=Winding.Track(Me.pos,out var arc,.812f);
            if(riding)
            {
                if(faceStep==0)
                    faceStep=Vector2.Dot(arc.Tangent,Vector2.up.Turn(yaw))>=0?1:-1;
                var face=270+Clamp(arc.step,0,Winding.Count)*(180f/14)+(faceStep<0?180:0);
                yaw=DeltaAngle(0,face);
                bearing=yaw;
                // On the climb a full chord lines the greatsword up with the wearer's head.
                float angleOffset=Me.weapon==HuntMoves.Heavy && faceStep>0?-12f:26.5f;
                stairDrift=-faceStep*angleOffset*SmoothStep(0,1,Clamp01(Min(arc.step,42-arc.step)*.613f));
            }
            else faceStep=0;
            if(!Inside || Building){turnStep=0;return;}
            float request=riding?1:0;
            if(!riding)
            {
                var p=Me.pos-Winding.Foot;
                var top=p.y>4;
                if(p.x>0 && p.x<2.34f && Abs(p.y-(top?7.7f:0))<.21f)
                {
                    var approach=InverseLerp(.664f,.203f,Abs(p.z-(top?1.18f:-1.18f)));
                    float aim=Abs(Sin(yaw*Deg2Rad));
                    request=approach*aim*InverseLerp(2.194f,.13f,p.x);
                    stairDrift=0;
                }
            }
            turnStep=MoveTowards(turnStep,request,dt*(request>turnStep?2.93f:2.223f));
            if(turnStep<=0)return;
            float blend=SmoothStep(0,1,turnStep);
            bearing+=blend*stairDrift;
            angle=Lerp(angle,58.52f+Clamp((pitch-14)*.23f,-6,6),blend);
            target.y-=.401f*blend;
            Eye.fieldOfView=Lerp(Eye.fieldOfView,77,blend);
        }
    }
}
