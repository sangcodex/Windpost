using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public enum Resting { None, Seated, Asleep, Scope, Pealing }

    public sealed partial class Hunter
    {
        public Resting rest;
        public Vector3 stand;
        public float restedAt,restYaw;
        internal bool AtRest=>rest!=Resting.None;
        internal bool RestValid=>(uint)rest<=4 && (!AtRest || !boat && !swimming && !scrambling &&
            restedAt>=0 && restedAt<1e9f && Abs(restYaw)<=180 && stand.sqrMagnitude<250000 && (stand-pos).sqrMagnitude<25);
        internal float RestPose(float time)=>Clamp01((time-restedAt)/(rest==Resting.Seated?.424f:1.018f));
    }

    public sealed partial class HuntGame
    {
        Resting restView;
        float orbit,tilt;

        // At the wall behind a bed the exploration lens can be forced inside the pillow.
        // Choose an open quarter of the room on entry, then keep the mouse orbit live.
        void RestCamera()
        {
            Cutaway(false);
            bool sleep=Me.rest==Resting.Asleep;
            var forward=Vector2.up.Turn(Me.yaw).Up(0);
            bool supper=!sleep && Inside && Abs(Me.pos.y-420)<.1f;
            var target=motors[Local].transform.position+(sleep?-forward*.903f+Vector3.up*.03f:
                Vector3.up*(supper?1.048f:.791f));
            float distance=Min(range,sleep?2.34f:2.61f);
            if(restView!=Me.rest)
            {
                float best=-1;
                for(int k=0;k<12;k++)
                {
                    float trial=Me.yaw+(sleep?105:supper?231:197)+30*((k+1)/2)*(k%2==0?1:-1);
                    float rise=sleep?32:supper?22:12;
                    float room=CameraRoom(target,Quaternion.Euler(rise,trial,0)*Vector3.back,distance);
                    float merit=room-.044f*k;
                    if(merit<=best)continue;
                    orbit=trial-yaw;tilt=rise-pitch;best=merit;
                    if(room>=distance-.05f)break;
                }
                restView=Me.rest;
            }
            var aim=Quaternion.Euler(Clamp(tilt+pitch,9,63),orbit+yaw,0);
            float roomLeft=CameraRoom(target,aim*Vector3.back,distance);
            Eye.fieldOfView=Clamp(Atan2(1.122f,roomLeft)*2*Rad2Deg,61,80);
            Eye.transform.SetPositionAndRotation(target+aim*Vector3.back*Max(1.37f,roomLeft),aim);
            Shader.SetGlobalVector(subjectId,roomLeft>1.38f?Vector4.zero:
                new Vector4(target.x,target.y,target.z,sleep?1.41f:1.04f));
        }

        internal bool Rest(int i,Resting mode,Vector3 where,float direction,string notice="works.rested")
        {
            var h=State.players[i];
            var mate=State.players[1-i];
            if(h.AtRest || h.boat || !h.ground || h.hp<=0 || h.swimming || h.scrambling || h.slide>0 ||
                State.fight.duel[i].cut!=Cut.Idle || (h.pos-where).sqrMagnitude>23 ||
                mate.active && (mate.pos-where).sqrMagnitude<.41f)
            {Notify(i,"rest.busy");return false;}
            h.stand=h.pos;
            h.restedAt=State.time;
            h.rest=mode;
            h.restYaw=DeltaAngle(0,h.yaw);
            h.yaw=direction;
            h.hands=h.vertical=h.speed=0;
            h.rope=default;
            h.stowed=true;
            Warp(i,where);
            Sound(mode==Resting.Seated?"wood":"chime",.83f);
            if(mode==Resting.Asleep)
            {
                h.hp=100;
                Notify(i,Save()?notice:"error.save");
            }
            return true;
        }

        bool RestingStep(int i,ref HuntInput input,float dt)
        {
            var h=State.players[i];
            if(!h.AtRest)return false;
            bool end=h.rest==Resting.Pealing && State.time-h.restedAt>=HuntKeep.ResumeAt;
            if(end || input.move.sqrMagnitude>.001f || input.interact || input.jump || input.attack || input.block ||
                input.dodge || input.skill || input.gear.action!=GearAction.None || h.hp<=0 ||
                input.works.command!=0 || State.fight.duel[i].cut==Cut.Hurt)
            {
                if(h.rest==Resting.Pealing)keep.TurnHandle(i);
                var stand=h.rest is Resting.Pealing or Resting.Scope?keep.ReleaseRig(i):h.stand;
                h.rest=Resting.None;
                Warp(i,stand+Vector3.up*.023f);
                input.interact=false;
                commands[i]=input;
                return false;
            }
            if(h.rest==Resting.Seated)
            {
                if(input.heal && h.hands<=0)keep.ShareMeal(i);
                h.hp=Min(100,h.hp+dt*2);
            }
            else if(h.rest==Resting.Scope)keep.AimGlass(i,input,dt);
            else if(h.rest==Resting.Pealing)keep.TurnHandle(i);
            commands[i]=default;
            return true;
        }
    }

    sealed partial class HuntMotion
    {
        Transform bag,streamer,quilt,skirtL,skirtR;
        bool stripped;

        internal Transform Quilt=>quilt;

        void PrepareBedding()
        {
            bag=pose.Joint("Bag");
            streamer=pose.Joint("Scarf");
            skirtL=pose.Joint("CoatL");skirtR=pose.Joint("CoatR");
            var cloth=new Carving();
            Vector3 Sample(int i,int j)
            {
                float t=i/16f*2-1;
                float z=.154f+j*.043f+.009f*Cos(3*t+j*.34f);
                float curve=1-SmoothStep(0,1,InverseLerp(.365f,1,Abs(t)));
                float y=.625f+curve*(.431f-j*.0059f)+.009f*Cos(15*t+j*.57f);
                // Leave a soft ridge where the folded mantle rests over the knees.
                float tuck=1-SmoothStep(0,1,Abs(j-10)*.157f);
                y+=.061f*tuck*(1-SmoothStep(0,1,Abs(t)*1.324f));
                return V(t*.608f,y,z);
            }
            var edge=Carving.Color(0xffdb92,Carving.Fabric);
            var wool=Carving.Color(0x23737a,Carving.Fabric);
            var wool2=Carving.Color(0x28626c,Carving.Fabric);
            for(int i=0;i<16;i++)
            for(int j=0;j<17;j++)
            {
                var a=Sample(i,j);
                var b=Sample(i+1,j);
                var c=Sample(i,j+1);
                var d=Sample(i+1,j+1);
                Color32 color=j==1 || j==14?edge:(i/2+j/3)%2==0?wool:wool2;
                cloth.Triangle(a,c,d,color);
                cloth.Triangle(d,b,a,color);
                if(j==0)cloth.Tube(a,b,.017f,wool,6);
                if(j==16)cloth.Quad(c,c.Flat().Up(.605f),d.Flat().Up(.605f),d,wool2);
            }
            quilt=Art.Surface(pose.root.parent,cloth.Mesh("Sea quilt"),Art.Finish("Enamel"));
            quilt.gameObject.SetActive(false);
        }

        void TravelPouches(bool rest)
        {
            if(!rest && quilt.gameObject.activeSelf)quilt.gameObject.SetActive(false);
            if(stripped==rest)return;
            stripped=rest;
            bag.gameObject.SetActive(!rest);
            streamer.gameObject.SetActive(!rest);
            if(!rest)skirtL.localScale=skirtR.localScale=Vector3.one;
        }

        void Settle(Hunter h,float time)
        {
            float breath=Sin(time*2.73f);
            var root=pose.root;
            bool seated=h.rest==Resting.Seated;
            float phase=h.RestPose(time);
            float sit=SmoothStep(0,1,phase);
            if(!seated)
            {
                Recline(h,phase,breath);
                return;
            }
            if(phase<1)
            {
                root.rotation=Quaternion.Euler(0,LerpAngle(h.restYaw,h.yaw,sit),0);
                root.position=Vector3.Lerp(h.stand,h.pos,sit)+Vector3.up*(Sin(PI*phase)*.078f);
            }
            hips.localPosition=V(0,Lerp(.58f,.565f,sit),sit*.097f);
            pose.Turn("Spine",sit*(8+breath*2)+Sin(PI*phase)*19);
            pose.Turn("Head",-4*sit,14*Sin(time*.63f));
            skirtL.localScale=skirtR.localScale=V(1,1,1-sit*.36f);
            for(int side=-1;side<=1;side+=2)
            {
                bool r=side<0;
                pose.Turn(r?"LegR":"LegL",-82*sit,0,side*4*sit);
                pose.Turn(r?"KneeR":"KneeL",89*sit);
                pose.Turn(r?"FootR":"FootL",-7*sit);
                pose.Turn(r?"CoatR":"CoatL",-87*sit,0,side*4*sit);
                pose.Turn(r?"ArmR":"ArmL",-19*sit,0,side*6);
                pose.Turn(r?"ElbowR":"ElbowL",-37*sit,-side*8);
            }
        }
        static Vector3 V(float x,float y,float z)=>new Vector3(x,y,z);
    }
}
