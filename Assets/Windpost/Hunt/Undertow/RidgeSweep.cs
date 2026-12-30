using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        const float Pounce=.556f;

        // The motor is centred at .769, 1.51 m tall with a .247 m radius.
        // Test the shell of the whole sweep against its tube and spherical caps.
        internal static bool SweptHunter(Vector3 a,Vector3 b,Vector3 feet,float radius)
        {
            float reach=.247f+radius;
            Vector2 line=(b-a).Flat();
            float along=Clamp01(Vector2.Dot((feet-a).Flat(),line)/Max(.000001f,line.sqrMagnitude));
            var near=a+(b-a)*along-feet;
            if(near.y>=.261f && near.y<=1.277f && near.Flat().sqrMagnitude<=reach*reach)return true;
            return Separation(a,b,feet+Vector3.up*.261f,out _)<=reach ||
                   Separation(a,b,feet+Vector3.up*1.277f,out _)<=reach;
        }

        static float ThunderRadius(QuayEnemy e)=>e.biting?1.81f:1.34f;

        void Undertake(int k,QuayEnemy e,float dt)
        {
            var kind=Foes[k].kind;
            float before=WatchPose.Phase(k,e);
            e.rush=Advance(e.rush,dt);
            float after=WatchPose.Phase(k,e);
            var front=Direction(e.yaw);
            var start=e.pos;
            if(kind==Fauna.Claw && e.rooted<=0)
            {
                float gain=SmoothStep(0,1,after)-SmoothStep(0,1,before);
                MoveEnemy(e,front*(gain*Pounce),k);
            }
            if(kind==Fauna.Veil)
            {
                if(before<.55f && after>=.55f)Shock(k,e,front);
            }
            else if(after>.17f)SweepAnchor(k,e,start,Max(before,.17f),after,front);
            if(e.stun>0)e.rush=0;
            if(e.rush>0)return;
            if(e.hear>0 && e.collisions==0 && e.stun<=0)
            {
                // The recorded footstep drew a full attack into empty ground.
                e.stun=e.exposed=1.23f;
                for(int seat=0;seat<2;seat++)
                    if(CanMeet(k,Players[seat]))game.Notify(seat,"watch.miss");
            }
            e.hear=0;
            e.recovery=e.stun>0?.28f:WatchPose.Rest(k);
        }

        void SweepAnchor(int k,QuayEnemy e,Vector3 start,float before,float after,Vector3 front)
        {
            int count=Max(1,CeilToInt((after-before)*28));
            var yaw=Quaternion.Euler(0,e.yaw,0);
            bool pair=Foes[k].kind==Fauna.Claw;
            var previous=WatchPose.Read(k,e,before);
            for(int step=1;step<=count;step++)
            {
                float f=(float)step/count;
                var p=WatchPose.Read(k,e,Lerp(before,after,f));
                var at=Vector3.Lerp(start,e.pos,f);
                var last=Vector3.Lerp(start,e.pos,(step-1f)/count);
                var a=last+yaw*previous.right;
                var b=at+yaw*p.right;
                var c=last+yaw*(pair?previous.left:Vector3.Lerp(previous.right,previous.blade,.51f));
                var d=at+yaw*(pair?p.left:Vector3.Lerp(p.right,p.blade,.51f));
                for(int i=0;i<2;i++)
                {
                    var h=Players[i];
                    if((e.collisions&(1<<i))!=0 || !CanMeet(k,h))continue;
                    if(!SweptHunter(a,b,h.pos,pair?.112f:.174f) && !SweptHunter(c,d,h.pos,pair?.112f:.22f))continue;
                    if(Blocked(AimPoint(k,e),Chest(h.pos)))continue;
                    e.collisions|=1<<i;
                    Receive(k,i,front);
                    if(e.stun>0)return;
                }
                previous=p;
            }
        }

        void Shock(int k,QuayEnemy e,Vector3 front)
        {
            float r=ThunderRadius(e);
            var pulse=e.web+Vector3.up*.28f;
            if(Blocked(AimPoint(k,e),pulse))return;
            for(int i=0;i<2;i++)
            {
                var h=Players[i];
                if(!CanMeet(k,h) || (h.pos-e.web).Flat().sqrMagnitude>r*r ||
                    Abs(h.pos.y-e.web.y)>1.12f || Blocked(pulse,Chest(h.pos)))continue;
                e.collisions|=1<<i;
                Receive(k,i,front);
                if(e.stun>0)return;
            }
        }
    }
}
