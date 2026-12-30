using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        public bool Cable(int i,float yaw)
        {
            if(!game.Host || !Able(Players[i]))return false;
            var d=Fight.duel[i];
            int k=Target(Players[i],7.5f,yaw);
            if(k<0 || d.lasso>0)return false;
            var e=Fight.enemies[k];
            if(e.armor<=0)return false;
            var anchor=NightWatch.Visitor(k)?WatchPose.Shell(k,e):Chest(e.pos);
            if(NightWatch.Visitor(k))
            {
                var actor=Players[i];
                if(Blocked(Chest(actor.pos),anchor))return false;
                if(d.cut==Cut.Idle)
                {
                    actor.yaw=Angle(e.pos-actor.pos);
                    actor.Act(Chore.Lever);
                }
            }
            e.armor=Max(0,e.armor-(e.wind>0?56:28));
            d.catchId=k;
            d.lasso=2.8f;
            if(e.armor<=0)
            {
                e.stun=e.exposed=1.4f;
                e.wind=e.rush=0;
            }
            d.Cue(e.armor<=0?Impact.Break:Impact.Steel,anchor);
            return true;
        }

        void EnemyStep(int k,float dt)
        {
            var e=Fight.enemies[k];
            var spec=Foes[k];
            e.pain=Advance(e.pain,dt);
            e.exposed=Advance(e.exposed,dt);
            if(NightWatch.Visitor(k)){Patrol(k,e,dt);return;}
            if(k==1)
            {
                e.stun=0;
                if(e.stop>0)e.stop=Advance(e.stop,dt);
                else Fight.post.Step(dt);
                foreach(var arrow in Fight.bolts)
                    if(arrow.mounting==0 && arrow.joint==PracticeSpring.ShieldSocket && arrow.stuck>0)
                        Fight.post.Carry(e,arrow);
                return;
            }
            if(e.entangle>0)Web(e,dt);
            if(e.hp<=0)
            {
                e.repel=default;
                if(e.rebirth>0)
                {
                    e.rebirth=Advance(e.rebirth,dt);
                    if(e.rebirth<=0)
                    {
                        bool seen=false;
                        foreach(var p in Players)if(p.active && (p.pos-spec.home).sqrMagnitude<225)seen=true;
                        var spot=game.World.field.Place(spec.home.Flat());
                        if(seen || Physics.CheckSphere(Chest(spot),.55f,SolidMask,QueryTriggerInteraction.Ignore))e.rebirth=15;
                        else Fight.enemies[k]=new QuayEnemy(k){pos=spot};
                    }
                }
                return;
            }
            if(e.burning>0)
            {
                Injure(e.cinderOwner,k,Min(dt,e.burning)*6);
                e.burning=Advance(e.burning,dt);
                if(e.hp<=0)return;
            }
            e.rooted=Advance(e.rooted,dt);
            e.pos.y=game.World.field.Height(e.pos.Flat());
            if(e.stop>0){e.stop=Advance(e.stop,dt);return;}
            if(e.repel.sqrMagnitude>0)
            {
                Vector2 shove=Vector2.ClampMagnitude(e.repel,dt*5.6f);
                if(MoveEnemy(e,shove.Up(0),k))e.repel-=shove;
                else e.repel=default;
            }
            e.hear=Advance(e.hear,dt);
            e.track=Advance(e.track,dt);
            e.recovery=Advance(e.recovery,dt);
            if(e.stun>0)
            {
                e.stun=Advance(e.stun,dt);
                e.rush=e.wind=0;
                return;
            }
            if(e.rush>0)
            {
                if(e.rooted>0)e.rush=0;
                else Ram(k,e,dt);
                return;
            }

            int nearest=-1;
            float range=spec.alert;
            bool asleep=true;
            for(int i=0;i<Players.Length;i++)
            {
                var h=Players[i];
                if(!Able(h) || k==3 && Watch.Awake && OnRidge(h.pos.Flat()) || k==0 && game.State.stage==0 && h.pos.z>13)continue;
                var delta=(h.pos-e.pos).Flat();
                float dist=delta.magnitude;
                if(dist<17)asleep=false;
                if(dist<spec.radius+.16f && Abs(h.pos.y-e.pos.y)<1.24f)
                {
                    var outward=dist>.015f?delta.normalized.Up(0):Direction(e.yaw);
                    game.Move(i,outward*Min(5*dt,spec.radius+.16f-dist));
                }
                if(dist>=range || Abs(h.pos.y-e.pos.y)>2.25f || Blocked(AimPoint(k,e),Chest(h.pos)))continue;
                nearest=i;
                range=dist;
            }
            if(e.wind>0)
            {
                e.wind=Advance(e.wind,dt);
                if(e.wind<=0)
                {
                    e.recovery=k==2?1.29f:1.05f;
                    if(spec.kind==Fauna.Boar && e.rooted<=0)
                    {
                        e.rush=.68f;
                        e.collisions=0;
                    }
                    else if(spec.kind==Fauna.Weaver && !e.biting)
                    {
                        e.entangle=SilkLife;
                        e.recovery=2.74f;
                    }
                    else Strike(k);
                }
                return;
            }
            if(e.recovery>(spec.kind==Fauna.Weaver?2.42f:.84f) || e.rooted>0)return;
            if(spec.kind==Fauna.Boar && e.recovery>0)return;
            bool home=(e.pos-spec.home).Flat().sqrMagnitude<96;
            bool lure=e.hear>0 && (e.lure-spec.home).Flat().sqrMagnitude<155;
            bool chase=nearest>=0 && !lure && home &&
                       (Players[nearest].pos-spec.home).Flat().sqrMagnitude<102;
            if(chase)
            {
                e.track=2.6f;
                e.memory=Players[nearest].pos;
            }
            bool search=!lure && e.track>0 && home;
            bool patrol=!search && !lure && k>2 && !asleep;
            Vector3 goal=lure?e.lure:search?e.memory:spec.home;
            if(patrol)
            {
                float cycle=Floor((game.State.time+k)/7f);
                var offset=Direction(cycle*129+k*44)*1.4f;
                if(Footing(k,spec.home,(spec.home+offset).Flat(),out var p))goal=p;
            }
            var dir=(goal-e.pos).Flat().Up(0);
            if(chase && range<spec.reach-.25f && (spec.kind!=Fauna.Weaver || range<1.72f || e.recovery<=0))
            {
                float angle=Angle(dir);
                e.yaw=MoveTowardsAngle(e.yaw,angle,dt*(k==2?86:245));
                if(e.recovery<=0 && Abs(DeltaAngle(e.yaw,angle))<13)
                {
                    e.wind=spec.prepare;
                    if(spec.kind==Fauna.Weaver)
                    {
                        e.biting=range<=2;
                        e.web=game.World.field.Place(goal.Flat());
                    }
                }
                return;
            }
            if(dir.sqrMagnitude<.19f)
            {
                if(search && !chase)e.track=0;
                return;
            }
            Pursue(k,e,goal,dt,patrol);
        }

        void Strike(int k)
        {
            var e=Fight.enemies[k];
            var front=Direction(e.yaw);
            for(int i=0;i<Players.Length;i++)
            {
                var h=Players[i];
                if(!Able(h))continue;
                if(InCone(h.pos-e.pos,front,e.biting?2:Foes[k].reach) && !Blocked(AimPoint(k,e),Chest(h.pos)))Receive(k,i,front);
            }
        }

        bool Receive(int k,int i,Vector3 front)
        {
            var e=Fight.enemies[k];
            var h=Players[i];
            var d=Fight.duel[i];
            if(d.cut==Cut.Step && d.age<.204f || d.cut==Cut.Roll && d.age<.279f)
            {
                d.grace=Counter;
                d.Cue(Impact.Dodge,Chest(h.pos));
                return false;
            }
            bool guard=d.cut==Cut.Guard && Vector3.Dot(Direction(h.yaw),-front)>.17f;
            if(guard && d.guard>0)
            {
                e.stun=1.2f;
                d.grace=Counter;
                d.parries++;
                d.stop=Stop(d,.047f);
                d.Cue(Impact.Parry,Chest(h.pos)-front*.42f);
                return true;
            }
            float damage=Foes[k].power*(guard?h.gear.pin==Brooch.Anchor?.08f:.21f:1)*(h.role==0?.82f:1);
            if(d.ward>0)damage*=.47f;
            if(guard)h.gear.Wear(h.weapon,1);
            h.hp=Max(0,h.hp-damage);
            if(!guard)StartCut(h,d,Cut.Hurt,default);
            d.recoil=Quaternion.Euler(0,-h.yaw,0)*front;
            game.Move(i,front*(guard?.088f:e.rush>0?.77f:.36f));
            d.Cue(guard?Impact.Block:Impact.Hurt,Chest(h.pos),-damage);
            return guard;
        }
        internal static bool InCone(Vector3 diff,Vector3 forward,float reach)
        {
            return Abs(diff.y)<1.35f && diff.Flat().sqrMagnitude<=reach*reach &&
                   Vector3.Dot(diff.Flat().normalized,forward.Flat())>=.5f;
        }
    }
}
