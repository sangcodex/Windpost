using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        const float SilkLife=2.5f;
        internal const float WebRadius=1.33f,AirborneWeb=2.16f;

        void Web(QuayEnemy e,float dt)
        {
            e.entangle=Advance(e.entangle,dt);
            if(e.entangle>AirborneWeb)return;
            for(int i=0;i<Players.Length;i++)
            {
                var h=Players[i];
                var d=Fight.duel[i];
                if(!Able(h) || d.immunity>0 || h.pos.y-e.web.y>.61f ||
                    (h.pos-e.web).Flat().sqrMagnitude>WebRadius*WebRadius || Blocked(Chest(h.pos),Chest(e.web)))continue;
                if(d.silk<=0)
                {
                    game.Notify(i,"fight.web");
                    d.Cue(Impact.Magic,Chest(h.pos));
                }
                d.silk=Max(d.silk,1.32f);
            }
        }

        internal void ClearSilk(Vector3 center,float radius)
        {
            foreach(var e in Fight.enemies)
                if(e.entangle>0 && (e.web-center).sqrMagnitude<radius*radius)e.entangle=0;
            for(int i=0;i<Players.Length;i++)
                if((Players[i].pos-center).sqrMagnitude<radius*radius)Fight.duel[i].silk=0;
        }

        void Ram(int k,QuayEnemy e,float dt)
        {
            var forward=Direction(e.yaw);
            var move=forward*Min(dt,e.rush)*8.84f;
            var nose=e.pos+forward*.53f;
            bool lane=Lane(k,nose,nose+move,out var hit);
            if(!lane || !MoveEnemy(e,move,k))
            {
                if(!lane)game.Wilds.ImpactWall(hit.collider);
                e.rush=0;
                e.stun=e.exposed=1.42f;
                e.pain=.244f;
                e.impact=-forward.Flat();
                return;
            }
            for(int i=0;i<Players.Length;i++)
            {
                var h=Players[i];
                var delta=h.pos-e.pos;
                if(!Able(h) || (e.collisions&(1<<i))!=0 || Abs(delta.y)>1 ||
                    (delta-forward*.61f).Flat().sqrMagnitude>.735f*.735f || Blocked(Chest(e.pos),Chest(h.pos)))continue;
                e.collisions|=1<<i;
                if(!Receive(k,i,forward))continue;
                e.rush=0;
                e.recovery=1.22f;
                if(e.stun>0)e.exposed=e.stun;
                return;
            }
            e.rush=Advance(e.rush,dt);
            if(e.rush<=0)e.recovery=1.41f;
        }
    }

    sealed partial class TideGlint
    {
        public void Web(Vector3 at,float size,float opacity)
        {
            var color=new Color(.67f,.93f,1);
            var center=at+Vector3.up*.12f;
            for(int j=0;j<8;j++)
            {
                var unit=Direction(j*45+14);
                var spoke=unit*size;
                var next=Direction(j*45+59)*size;
                Line(center,center+spoke,.03f,color,opacity*.78f);
                for(int n=1;n<=3;n++)
                {
                    float scale=n*.31f;
                    var a=center+spoke*scale;
                    var b=center+next*scale;
                    var mid=center+(spoke+next)*(.43f*scale)+Vector3.up*.043f;
                    Line(a,mid,.022f,color,opacity);
                    Line(mid,b,.022f,color,opacity);
                }
            }
        }

        public void Silk(QuayEnemy e,EnemyProfile profile)
        {
            if(e.wind>0 && !e.biting && e.entangle<=0)
            {
                var point=e.web+Vector3.up*.06f;
                float u=1-e.wind/profile.prepare;
                Ring(point,e.yaw,360,HuntCombat.WebRadius,.084f,Tints[4],.86f);
                Ring(point,e.yaw,360,HuntCombat.WebRadius*u,.051f,Color.white,.85f);
            }
            else if(e.entangle>HuntCombat.AirborneWeb)
            {
                float u=InverseLerp(2.5f,HuntCombat.AirborneWeb,e.entangle);
                Vector3 at=Vector3.Lerp(e.pos+Vector3.up*.65f,e.web,u)+Vector3.up*(4.9f*u*(1-u));
                Web(at,.1f+u*u*1.23f,1);
            }
            else if(e.entangle>0)Web(e.web,HuntCombat.WebRadius,Clamp01(e.entangle*4));
        }

        public void Charge(QuayEnemy e,EnemyProfile spec)
        {
            var a=e.pos+Vector3.up*.077f;
            var forward=Direction(e.yaw);
            var b=a+forward*spec.reach;
            var side=Direction(e.yaw+90)*.68f;
            var orange=new Color(1,.17f,.061f);
            float advance=1-e.wind/spec.prepare;
            Strip(a-side,a+side,b+side,b-side,orange,.26f,.15f);
            Line(a-side,b-side,.042f,orange);
            Line(a+side,b+side,.042f,orange);
            for(int j=0;j<=4;j++)
            {
                var at=a+forward*(.85f+1.28f*j);
                float alpha=Clamp01(advance*5-j);
                Line(at-side*.63f,at+forward*.35f,.066f,Color.white,alpha);
                Line(at+side*.63f,at+forward*.35f,.066f,Color.white,alpha);
            }
        }
    }
}
