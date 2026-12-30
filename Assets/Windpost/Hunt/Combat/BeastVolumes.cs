using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        static Vector3 AimPoint(int k,QuayEnemy e)=>NightWatch.Visitor(k)?WatchPose.Core(k,e):
            e.pos+Vector3.up*Foes[k].AimHeight;

        // The cord-wrapped post has no physics collider. Only stop the inward
        // part of a stride. A sidestep can still travel around the post.
        internal void ClearRack(int seat,Vector3 position,ref Vector3 delta)
        {
            ClearVisitor(seat,position,ref delta);
            var offset=position-Fight.enemies[1].pos;
            if(Abs(offset.y)>1.4f || Abs(offset.x)>2 || Abs(offset.z)>2)return;
            float distance=offset.Flat().magnitude;
            if(distance<.001f || distance>1+delta.Flat().magnitude)return;
            var outward=offset.Flat().Up(0)/distance;
            float clearance=Swing(Fight.duel[seat].cut)?.71f:.657f;
            float overlap=Vector3.Dot(delta,outward)+Max(0,distance-clearance);
            if(overlap<0)delta-=outward*overlap;
        }

        static float TiltToward(int k,QuayEnemy e,Hunter h)
        {
            if(!NightWatch.Visitor(k) || Missile(h.weapon))return 0;
            var to=e.pos-h.pos;
            float lift=to.y+Foes[k].AimHeight-.894f;
            return Clamp(Atan2(lift,Max(.76f,to.Flat().magnitude-.12f))*Rad2Deg,-39,31);
        }

        // Test the actual finisher arc, including the forward step and each
        // active wrist. Run only for exposed enemies in the interaction cone.
        bool WithinFinish(Hunter h,int k)
        {
            var e=Fight.enemies[k];
            var forward=(e.pos-h.pos).Flat().normalized.Up(0);
            var face=Quaternion.Euler(0,Angle(forward),0);
            var step=forward*Timing(Cut.Finish,h.weapon).step;
            float pitch=TiltToward(k,e,h);
            bool pair=h.weapon==Twins;
            const int Samples=16;
            for(int j=0;j<=Samples;j++)
            {
                float t=j/(float)Samples;
                var origin=h.pos+step*SmoothStep(0,1,t);
                for(int side=0;side<=(pair?1:0);side++)
                {
                    if(pair && (side==0?t>.78f:t<.22f))continue;
                    Blade(Cut.Finish,h.weapon,t,out var a,out var b,side==1,pitch);
                    var grip=origin+face*a;
                    if(!TouchBeast(k,e,grip,origin+face*b,out var point))continue;
                    if(!Blocked(grip,point) && !Blocked(Chest(h.pos),point))return true;
                }
            }
            return false;
        }

        // Authored in metres from the loaded WPM3 pivots. A single hit mask covers every part of an animal.
        internal static bool TouchBeast(int k,QuayEnemy e,Vector3 a,Vector3 b,out Vector3 contact,
                                        PracticeSpring post=default)
        {
            var spec=Foes[k];
            contact=default;
            float best=2;
            Quaternion yaw=Quaternion.Euler(0,-e.yaw,0);
            Vector3 start=yaw*(a-e.pos),line=yaw*(b-a);
            void Part(float x,float y,float z,float w,float h,float depth)
            {
                var normal=new Vector3(1/(w+.072f),1/(h+.072f),1/(depth+.072f));
                Vector3 p=Vector3.Scale(start-new Vector3(x,y,z),normal);
                float c=p.sqrMagnitude-1;
                if(c<=0){best=0;return;}
                Vector3 v=Vector3.Scale(line,normal);
                float u=v.sqrMagnitude,d=Vector3.Dot(p,v);
                float disc=d*d-u*c;
                if(d>=0 || u<.000001f || disc<0)return;
                float t=(-d-Sqrt(disc))/u;
                if(t<best && t<=1)best=t;
            }
            void Volume(Vector3 at,float w,float h,float depth)=>Part(at.x,at.y,at.z,w,h,depth);
            switch(spec.kind)
            {
                case Fauna.Warden:
                case Fauna.Claw:
                case Fauna.Veil:
                    var pose=WatchPose.Read(k,e);
                    Volume(pose.core,.114f,.115f,.092f);
                    if(spec.kind==Fauna.Warden)
                    {
                        if(e.armor>0)Volume(pose.guard,.278f,.295f,.078f);
                        Volume(pose.head+pose.body*Vector3.up*.161f,.274f,.293f,.247f);
                        Volume(pose.hip+pose.body*Vector3.up*.28f,.354f,.434f,.24f);
                        Volume(pose.left,.141f,.161f,.151f);
                        Volume(pose.elbow,.138f,.164f,.154f);
                        Volume(pose.blade,.155f,.153f,.162f);
                        for(int d=-1;d<=1;d+=2)Part(d*.175f,.329f,0,.138f,.32f,.176f);
                    }
                    else if(spec.kind==Fauna.Claw)
                    {
                        if(e.armor>0)Volume(pose.guard,.28f,.206f,.24f);
                        Volume(pose.hip,.306f,.163f,.314f);
                        Volume(pose.left,.102f,.098f,.12f);
                        Volume(pose.right,.102f,.098f,.12f);
                    }
                    else
                    {
                        float r=Lerp(.39f,.31f,pose.bell);
                        Volume(pose.crest+Vector3.up*.102f,r,Lerp(.141f,.229f,pose.bell),r);
                        Volume(pose.hip-Vector3.up*.112f,.165f,.176f,.11f);
                    }
                    break;
                case Fauna.Dummy:
                    // The rope core, shoulder bar and canting shield share a
                    // hit mask. Work in each moving joint's own coordinates.
                    var torso=Quaternion.Inverse(post.Body);
                    start=torso*(start-PracticeSpring.Fulcrum);
                    line=torso*line;
                    Part(0,.54f,0,.265f,.53f,.24f);
                    Part(0,1.1f,0,.176f,.19f,.174f);
                    Part(0,.707f,0,.634f,.086f,.093f);
                    var face=Quaternion.Inverse(post.Shield);
                    start=face*(start-PracticeSpring.Handle);
                    line=face*line;
                    Part(0,0,.068f,.353f,.353f,.081f);
                    break;
                case Fauna.Crab:
                    Part(0,.556f,0,.68f,.48f,.58f);
                    float raise=Clamp01(e.wind/spec.prepare);
                    for(int side=-1;side<=1;side+=2)
                        Part(side*.73f,.52f+.25f*raise,.63f,.24f,.216f,.378f);
                    break;
                case Fauna.Tortoise:
                    Part(0,.791f,.01f,1.42f,.743f,1.683f);
                    Part(0,.746f,1.811f,.472f,.361f,.485f);
                    Part(0,1.54f,-.21f,.94f,.54f,.98f);
                    break;
                case Fauna.Boar:
                    Part(0,.692f,-.13f,.408f,.479f,.686f);
                    Part(0,.673f,.745f,.366f,.337f,.454f);
                    break;
                case Fauna.Weaver:
                    Part(0,.64f,-.21f,.485f,.481f,.63f);
                    Part(0,.55f,.429f,.343f,.274f,.328f);
                    for(int side=-1;side<=1;side+=2)
                        Part(side*.616f,.397f,-.049f,.36f,.254f,.691f);
                    break;
                case Fauna.Jelly:
                    Part(0,spec.scale*.258f+.06f*Abs(Sin(e.gait)),0,
                         spec.scale*.354f,spec.scale*.27f,spec.scale*.343f);
                    break;
            }
            if(best>1)return false;
            contact=a+best*(b-a);
            return true;
        }
    }
}
