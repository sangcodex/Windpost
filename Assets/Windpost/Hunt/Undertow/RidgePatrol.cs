using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        Vector3 lastOpening;
        float blockedFor;

        bool Fenced(QuayEnemy e,float dt)
        {
            if((lastOpening-e.pos).Flat().sqrMagnitude>.19f)
            {
                lastOpening=e.pos;
                blockedFor=0;
                return false;
            }
            blockedFor+=dt;
            if(blockedFor<4.25f)return false;
            Hush(false,"watch.blocked");
            return true;
        }

        void Patrol(int k,QuayEnemy e,float dt)
        {
            if(!Watch.Visible(k))return;
            var spec=Foes[k];
            e.track=Repeat(e.track+dt*(spec.kind==Fauna.Warden?2.54f:3.9f),PI*2);
            if(!PatrolGround(k,e.pos.Flat(),out var at))
            {
                if(Watch.Awake)Hush(false);
                Watch.open=false;
                return;
            }
            e.pos=at;
            if(!Watch.Awake)
            {
                Observe(k,e,dt);
                return;
            }

            if(e.burning>0)
            {
                Injure(e.cinderOwner,k,Min(dt,e.burning)*6);
                e.burning=Advance(e.burning,dt);
            }
            if(e.hp<=0)return;
            e.rooted=Advance(e.rooted,dt);
            if(e.stop>0){e.stop=Advance(e.stop,dt);return;}
            if(e.repel.sqrMagnitude>0)
            {
                Vector2 shove=Vector2.ClampMagnitude(e.repel,dt*5.6f);
                if(MoveEnemy(e,shove.Up(0),k))e.repel-=shove;
                else e.repel=default;
            }
            e.hear=Advance(e.hear,dt);
            e.recovery=Advance(e.recovery,dt);
            if(e.stun>0)
            {
                e.stun=Advance(e.stun,dt);
                e.rush=e.wind=0;
                return;
            }
            if(e.rush>0)
            {
                Undertake(k,e,dt);
                return;
            }
            if(e.wind>0)
            {
                e.wind=Advance(e.wind,dt);
                if(e.wind<=0)
                {
                    e.rush=WatchPose.Span(k);
                    e.collisions=0;
                }
                return;
            }
            if(e.rooted>0 || e.recovery>WatchPose.Rest(k)-.42f)return;
            if(e.hear>0)
            {
                Misdirect(k,e,dt);
                return;
            }

            int seat=-1;
            float best=999;
            bool clear=false;
            for(int i=0;i<2;i++)
            {
                var h=Players[i];
                if(!CanMeet(k,h))continue;
                float distance=(h.pos-e.pos).Flat().magnitude;
                bool visible=!Blocked(AimPoint(k,e),Chest(h.pos));
                float score=distance+(visible?0:spec.alert);
                // Salt on a wet coat is conductive. Sharing a warning spreads risk
                // between archers and the person screening for them.
                if(visible && spec.kind==Fauna.Veil && distance<=spec.reach)
                    score-=h.wet>0?3:Missile(h.weapon)?1.25f:0;
                if(score>=best)continue;
                best=score;
                seat=i;
                clear=visible;
            }
            if(seat<0)
            {
                Approach(k,e,spec.home,dt);
                return;
            }

            var target=Players[seat];
            var dir=(target.pos-e.pos).Flat();
            float distanceTo=dir.magnitude;
            float space=spec.radius+.18f;
            var forward=distanceTo>.005f?dir.normalized.Up(0):Direction(e.yaw);
            if(distanceTo<space && Abs(e.pos.y-target.pos.y)<1.4f)
                MoveEnemy(e,-forward*Min(space-distanceTo,dt*3.1f),k);
            var facing=Angle(forward);
            if(e.recovery>0 && clear)
            {
                bool skip=spec.kind==Fauna.Veil && distanceTo<2.96f || spec.kind==Fauna.Claw && e.armor<=0;
                if(skip || distanceTo<space+.29f)
                {
                    Retire(k,e,forward,dt,skip);
                    e.yaw=MoveTowardsAngle(e.yaw,facing,dt*214);
                    return;
                }
            }
            if(!clear || distanceTo>spec.reach)
            {
                if(Fenced(e,dt))return;
                Approach(k,e,target.pos,dt);
                return;
            }
            e.yaw=MoveTowardsAngle(e.yaw,facing,dt*(spec.kind==Fauna.Warden?156:302));
            if(e.recovery>0 || Abs(DeltaAngle(e.yaw,facing))>6)return;
            RaiseWarning(k,e,target.pos,target.wet>0);
        }

        void Misdirect(int k,QuayEnemy e,float dt)
        {
            var diff=e.lure-e.pos;
            if(diff.Flat().magnitude>Foes[k].reach || Blocked(AimPoint(k,e),Chest(e.lure)))
            {
                Approach(k,e,e.lure,dt);
                return;
            }
            if(diff.Flat().sqrMagnitude>.02f)
            {
                float face=Angle(diff);
                e.yaw=MoveTowardsAngle(e.yaw,face,dt*210);
                if(Abs(DeltaAngle(e.yaw,face))>6)return;
            }
            if(e.recovery>0)return;
            RaiseWarning(k,e,e.lure,false);
            e.hear=e.wind+WatchPose.Span(k)+.27f;
        }

        void RaiseWarning(int k,QuayEnemy e,Vector3 target,bool wet)
        {
            var spec=Foes[k];
            blockedFor=0;
            e.wind=spec.prepare;
            if(spec.kind==Fauna.Warden)
                e.web=game.World.field.Place(e.pos.Flat()+Direction(e.yaw).Flat()*.97f);
            if(spec.kind==Fauna.Veil)
            {
                var bank=target.Flat();
                e.web=game.World.field.Place(bank);
                e.biting=wet || game.Tides.Level(bank)>e.web.y+.02f;
            }
        }

        void Approach(int k,QuayEnemy e,Vector3 goal,float dt)
        {
            if(!PatrolGround(k,goal.Flat(),out var spot))spot=game.World.field.Place(goal.Flat());
            if((spot-e.pos).Flat().sqrMagnitude<.055f)return;
            Pursue(k,e,spot,dt,false);
        }

        void Retire(int k,QuayEnemy e,Vector3 forward,float dt,bool wide)
        {
            float side=(e.hits&1)==0?1:-1;
            var step=Quaternion.Euler(0,side*(wide?25:59),0)*-forward*dt*(wide?1.71f:1.09f);
            if(!MoveEnemy(e,step,k))MoveEnemy(e,Quaternion.Euler(0,-side*104,0)*step,k);
        }

        Vector2 Shoal(Vector2 fallback)
        {
            // Follow the moving intertidal line, including a player-controlled inlet.
            float best=.27f;
            var candidate=fallback;
            for(int i=0;i<=12;i++)
            {
                var at=new Vector2(-5.83f+i*.159f,-25.79f);
                float depth=game.Tides.Level(at)-game.World.field.Ground(at);
                float miss=Abs(depth-.434f);
                if(miss>=best || !HarborSpace(at,1.05f))continue;
                best=miss;candidate=at;
            }
            return candidate;
        }

        void Observe(int k,QuayEnemy e,float dt)
        {
            Vector3 target=default;
            float proximity=6.6f;
            foreach(var h in Players)
            {
                if(!h.active || h.boat || Abs(h.pos.y-e.pos.y)>2.7f)continue;
                float r=(h.pos-e.pos).Flat().magnitude;
                if(r>=proximity)continue;
                proximity=r;target=h.pos;
            }
            if(proximity<1.72f)
            {
                var towards=proximity<.005f?Direction(129*k):(target-e.pos).Flat().normalized.Up(0);
                e.yaw=MoveTowardsAngle(e.yaw,Angle(towards),dt*150);
                if(proximity<1.19f)Retire(k,e,towards,dt,true);
                return;
            }

            var spec=Foes[k];
            e.recovery=Advance(e.recovery,dt);
            if(e.recovery<=0)
            {
                float angle=k*83+Floor(game.State.time/5.6f)*137;
                Vector2 goal=spec.home.Flat()+Direction(angle).Flat()*1.66f;
                bool bathe=spec.kind==Fauna.Claw && Cos(angle*Deg2Rad)>.2f;
                if(bathe)goal=Shoal(goal);
                if(!PatrolGround(k,goal,out e.memory))e.memory=game.World.field.Place(spec.home.Flat());
                e.recovery=bathe?7.84f:5.6f;
            }
            if(e.recovery>1.34f && (e.memory-e.pos).Flat().sqrMagnitude>.024f)
                Pursue(k,e,e.memory,dt,true);
            else if(proximity<4.4f)
                e.yaw=MoveTowardsAngle(e.yaw,Angle(target-e.pos),dt*58);
        }
    }
}
