using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        bool arriving;
        const float ArrivalTime=3.84f;
        internal bool Arriving=>arriving;
        float portrait,originYaw,originPitch,look;
        bool kneeling;

        void CubPortrait(float dt,ref Vector3 target,ref float bearing,ref float angle)
        {
            bool close=Me.hands>0 && Me.gesture==Chore.Share && !Inside && !Building && !Me.boat &&
                Me.speed<.2f && Me.hp>0 && !Me.pole.Active && State.fight.duel[Local].cut==Cut.Idle;
            if(close && !kneeling)
            {
                originYaw=yaw;originPitch=pitch;
                float delta=DeltaAngle(Me.yaw,yaw);
                look=Me.yaw+(delta<=10?-93:93);
            }
            kneeling=close;
            float desired=close?Clamp01(Me.hands*2.3f):0;
            if(Inside || Building || Me.boat)portrait=0;
            portrait=MoveTowards(portrait,desired,dt*(close?2.54f:4.5f));
            if(portrait<=0)return;
            float blend=SmoothStep(0,1,portrait);
            var center=Vector3.Lerp(Me.pos,port.Cub,.443f)+Vector3.up*.652f;
            target=Vector3.Lerp(target,center,blend);
            angle=Lerp(angle,Clamp(12+pitch-originPitch,-8,41),blend);
            bearing=LerpAngle(bearing,look+DeltaAngle(originYaw,yaw),blend);
            Eye.fieldOfView=Lerp(Eye.fieldOfView,49,blend);
        }

        void ArrivalInput(in HuntInput command)
        {
            if(!arriving)return;
            if(State.time>=ArrivalTime || State.stage>0 || !Tides.FerryPresent || !ready ||
               Abs(DeltaAngle(yaw,180))>1.6f || Abs(pitch-14)>.96f || Abs(range-4.65f)>.09f ||
               command.Edge || command.held || command.block || command.move.sqrMagnitude>.0001f ||
               paused || inventory || Building || Inside || Me.hp<100 || Me.boat || Me.AtRest ||
               (Me.pos.Flat()-new Vector2(0,16)).sqrMagnitude>.21f)
                arriving=false;
        }

        void Crane(ref Vector3 p,ref Quaternion view)
        {
            if(!arriving)return;
            float u=SmoothStep(0,1,State.time/ArrivalTime);
            Vector3 focus=Tides.FerryAt.Up(1.07f);
            Vector3 start=focus+new Vector3(2.83f,.87f,3.17f);
            Vector3 near=focus+new Vector3(1.58f,1.54f,1.72f);
            Vector3 end=p+new Vector3(-.54f,-.17f,1.36f);
            var a=Vector3.Lerp(start,near,u);
            var b=Vector3.Lerp(near,end,u);
            var c=Vector3.Lerp(end,p,u);
            Vector3 next=Vector3.Lerp(Vector3.Lerp(a,b,u),Vector3.Lerp(b,c,u),u);
            var opening=Quaternion.LookRotation(Vector3.Lerp(focus,
                new Vector3(-1.47f,2.21f,15.69f),SmoothStep(0,1,u*2.35f))-next);
            view=Quaternion.Slerp(opening,view,SmoothStep(0,1,u*1.29f-.29f));
            p=next;
            Eye.fieldOfView=Lerp(49,Eye.fieldOfView,u);
        }

        void ArrivalTitle()
        {
            float f=1-SmoothStep(0,1,(State.time-2.17f)/.86f);
            Color was=GUI.color;
            GUI.color=new Color(1,1,1,f);
            float x=53,y=height-226;
            Bar(x-19,y+2,4,88,Gold,2);
            Text(T("port.title"),x+2,y+3,460,62,49,Dark,false,true);
            Text(T("port.title"),x,y,460,62,49,Paper,false,true);
            Text(T("port.inlet"),x+1,y+63,462,34,19,Dark);
            Text(T("port.inlet"),x,y+61,462,34,19,Paper);
            GUI.color=was;
        }
    }
}
