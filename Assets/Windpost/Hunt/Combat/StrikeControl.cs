using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class HuntCombat
    {
        // The buffer stores one intention, including the direction at the button edge.
        static void BufferInput(Hunter h,Duel d,HuntInput input)
        {
            bool raise=input.guardTap || (input.block && !d.wasBlock);
            d.wasBlock=input.block;
            if(input.release || !input.held)d.winding=false;
            var press=input.dodge?Intent.Evade:input.execute?Intent.Finish:input.skill?Intent.Rune:
                input.switchWeapon?Intent.Change:input.attack?Intent.Attack:raise?Intent.Guard:Intent.None;
            if(press==Intent.None || d.queued==Intent.Evade && d.stored>0)return;
            if(d.queued==Intent.Guard && press==Intent.Attack)return;
            d.queued=press;
            d.queuedYaw=d.cut==Cut.Idle || d.cut==Cut.Guard?h.yaw:input.yaw;
            d.queuedMove=input.move;
            d.running=input.sprint;
            d.stored=h.weapon==Heavy?.266f:Buffer;
            if(press==Intent.Guard)d.guardPress=d.stored;
        }

        static float Stop(Duel d,float seconds)=>seconds*(1-.5f*d.suspension);

        int Opening(Hunter h)
        {
            if(!Able(h) || Missile(h.weapon))return -1;
            int best=-1;
            float reach=1.32f;
            for(int k=0;k<Fight.enemies.Length;k++)
            {
                var e=Fight.enemies[k];
                if(e.hp<=0 || !CanMeet(k,h) || e.exposed<=0 || e.stun<=0 || e.repel.sqrMagnitude>.0001f)continue;
                float gap=(e.pos-h.pos).magnitude-Range(k);
                if(gap>=reach || Blocked(Chest(e.pos),Chest(h.pos)) || !WithinFinish(h,k))continue;
                best=k;
                reach=gap;
            }
            return best;
        }

        static bool ResponseWindow(Duel d,int w,out bool stepOut,out bool follow)
        {
            var span=Timing(d.cut,w);
            bool ready=d.cut==Cut.Idle || d.cut==Cut.Guard;
            bool recovery=Swing(d.cut) && d.age>=span.end;
            stepOut=d.cut==Cut.Step && d.age>.218f || d.cut==Cut.Roll && d.age>.447f;
            follow=ready || stepOut || recovery && d.age>=Lerp(span.end,span.total,w==Twins?.31f:.418f);
            return ready || recovery || stepOut || d.cut==Cut.Draw;
        }

        internal bool CanFinish(int i)=>ResponseWindow(Fight.duel[i],Players[i].weapon,out _,out _) &&
            Opening(Players[i])>=0;

        void StartCut(Hunter hero,Duel d,Cut cut,Vector3 move,int opening=-1)
        {
            d.ClearInput();
            d.cut=cut;
            d.age=d.hover=0;
            d.sent=d.winding=d.groundCue=d.wallCue=false;
            d.mask=d.offMask=d.finishing=0;
            d.aim=hero.yaw;
            d.strike=hero.weapon;
            d.tilt=0;
            if(cut!=Cut.Crush)d.charge=0;
            if(cut==Cut.Hurt)
            {
                d.combo=0;d.grace=d.chain=d.guard=d.stop=0;
                return;
            }
            if(cut==Cut.Step || cut==Cut.Roll)
            {
                d.silk=0;
                d.immunity=1.26f;
                if(move.sqrMagnitude>.05f)d.aim=Angle(move);
                d.retry=(hero.gear.pin==Brooch.Feather?.4f:.54f)+(cut==Cut.Roll?.18f:0);
                d.dodges++;
            }
            else if(Swing(cut))
            {
                int k=cut==Cut.Finish?opening:Missile(hero.weapon) && cut!=Cut.Cast?
                    Focus(hero,d,16,d.aim,out _):Target(hero,Missile(hero.weapon)?14:3.45f,d.aim);
                if(k>=0)
                {
                    var delta=Fight.enemies[k].pos-hero.pos;
                    if(delta.Flat().sqrMagnitude>.001f)d.aim=Angle(delta);
                    if(cut!=Cut.Cast)d.tilt=TiltToward(k,Fight.enemies[k],hero);
                    if(cut==Cut.Finish)
                    {
                        d.finishing=k+1;
                        // Reserve only the last fraction of the opening. The
                        // first hit still consumes it for both players.
                        var target=Fight.enemies[k];
                        float hold=Timing(cut,d.strike).end+1f/45;
                        target.exposed=Max(target.exposed,hold);
                        target.stun=Max(target.stun,hold);
                    }
                }
                d.series++;
                if(cut==Cut.Cast)d.combo=0;
                if(cut==Cut.Counter)d.grace=0;
            }
            hero.stowed=false;
            hero.hands=0;
        }

        static bool AttackShape(Cut cut)=>cut>=Cut.Slash && cut<=Cut.Point;

        void Light(Hunter h,Duel d,HuntInput input,Vector3 move,bool stepOut)
        {
            int w=h.weapon;
            bool melee=!Missile(w);
            bool after=stepOut || d.retry>(w==Twins?.085f:.166f) && d.cut==Cut.Idle;
            bool rush=d.running && move.sqrMagnitude>.21f &&
                Vector3.Dot(move.normalized,Direction(d.queuedYaw))>.42f;
            bool oath=w==Heavy && StarfallWardrobe.Look(h.appearance).DefaultSkin==StarfallWardrobe.Kael;
            d.combo=d.chain>0?d.combo%(melee && !oath?4:3)+1:1;
            var cut=d.grace>0?Cut.Counter:melee && !h.ground?Cut.Plunge:
                melee && after?Cut.Return:melee && rush?Cut.Rush:
                d.combo==4?Cut.Turn:(Cut)d.combo;
            StartCut(h,d,cut,move);
            d.winding=AttackShape(cut) && input.held && !input.release;
            d.preparation=cut;
        }

        void HandleInput(Hunter h,Duel d,HuntInput input)
        {
            int w=h.weapon;
            if(d.cut==Cut.Guard && !input.block && d.age>.083f)d.cut=Cut.Idle;
            if((Swing(d.cut) || d.cut==Cut.Draw) && d.strike!=w)d.Interrupt();
            bool cancel=ResponseWindow(d,w,out bool stepOut,out bool follow);
            bool guard=d.queued==Intent.Guard || d.queued==Intent.None && input.block;
            var move=d.queuedMove.Up(0);

            if(d.queued==Intent.Evade && d.retry<=0 && cancel)
                StartCut(h,d,d.running && h.ground?Cut.Roll:Cut.Step,move);
            else if(d.queued==Intent.Rune && d.cool<=0 && (follow || d.cut==Cut.Draw))
            {
                h.yaw=d.queuedYaw;
                StartCut(h,d,Cut.Cast,move);
            }
            else if(d.queued==Intent.Change && (follow || d.cut==Cut.Draw))
            {
                d.Interrupt();
                d.wasBlock=input.block;
                h.weapon=(h.weapon+1)%Labels.Length;
                h.Act(Chore.Change);
                d.Cue(Impact.Steel,Chest(h.pos));
            }
            else if(d.queued==Intent.Finish && cancel)
            {
                int target=Opening(h);
                if(target>=0)StartCut(h,d,Cut.Finish,move,target);
                else d.ClearInput();
            }
            else if(d.queued==Intent.Attack && follow)
            {
                h.yaw=d.queuedYaw;
                Light(h,d,input,move,stepOut);
            }
            else if(guard && cancel && d.cut!=Cut.Guard)
            {
                bool fresh=d.guardPress>0 && d.guardRest<=0;
                if(d.queued==Intent.Guard)h.yaw=d.queuedYaw;
                StartCut(h,d,Cut.Guard,move);
                d.guard=fresh?(w==Spear?.225f:.169f)+(h.gear.pin==Brooch.Anchor?.061f:0):0;
                if(fresh)d.guardRest=.294f;
                d.guardPress=0;
            }
        }

        void Wind(Hunter h,Duel d,HuntInput input,float dt)
        {
            int w=h.weapon;
            float delay=HoldDelay(d.preparation,w);
            // An up edge ends the previous interval. Counting this tick as
            // held turns identical taps into heavy strikes at lower rates.
            if(input.held && !input.release)d.age=Min(2.5f,d.age+dt);
            d.aim=Missile(w)?input.yaw:MoveTowardsAngle(d.aim,input.yaw,dt*(w==Heavy?58:126));
            h.yaw=d.aim;
            if(!Missile(w) && (Watch.Playing || d.tilt!=0))
            {
                int k=Target(h,3.45f,d.aim);
                float level=k<0?0:TiltToward(k,Fight.enemies[k],h);
                d.tilt=MoveTowards(d.tilt,level,dt*137);
            }
            d.charge=Clamp01((d.age-delay)/(w==Heavy?.87f:w==Bow?.665f:.58f));
            if(input.held && !input.release)return;
            // A quick release continues the original stroke without a second wind-up.
            bool charged=d.age+1e-6f>=delay;
            float progress=DrawProgress(d,w);
            d.cut=charged?Cut.Crush:d.preparation;
            d.winding=false;
            float start=Timing(d.cut,w).start;
            d.age=charged?(start-ReleaseLead)*progress:Max(0,start-.002f);
        }

        void PlayerStep(int i,float dt,HuntInput input,bool first)
        {
            var h=Players[i];
            var d=Fight.duel[i];
            d.retry=Advance(d.retry,dt);
            d.cool=Advance(d.cool,dt);
            d.lasso=Advance(d.lasso,dt);
            d.silk=Advance(d.silk,dt);
            d.immunity=Advance(d.immunity,dt);
            d.guardRest=Advance(d.guardRest,dt);
            d.trainingTime=Advance(d.trainingTime,dt);
            if(!Able(h))
            {
                d.Interrupt();
                return;
            }
            if(first)
            {
                d.suspension=input.suspension;
                if(input.sheltered || (d.cut==Cut.Draw || d.winding) && !input.held && !input.release)
                    d.DiscardPending();
                bool aiming=Missile(h.weapon) && d.winding;
                if(!Missile(h.weapon) || !Swing(d.cut) || d.sent || aiming)
                {
                    d.elevation=input.elevation;
                    d.freeAim=input.freeAim;
                    if(aiming)d.aim=input.yaw;
                }
                if(input.sheltered)d.wasBlock=input.block;
                else BufferInput(h,d,input);
            }
            if(d.stop>0)
            {
                d.stop=Advance(d.stop,dt);
                return;
            }
            d.grace=Advance(d.grace,dt);
            d.chain=Advance(d.chain,dt);
            d.guardPress=Advance(d.guardPress,dt);
            d.stored=Advance(d.stored,dt);
            if(d.stored<=0)d.ClearInput();
            HandleInput(h,d,input);
            d.guard=Advance(d.guard,dt);
            if(d.cut==Cut.Idle)return;
            if(d.cut==Cut.Guard){d.age+=dt;return;}
            if(d.cut==Cut.Draw){Wind(h,d,input,dt);return;}
            h.yaw=d.aim;
            int w=h.weapon;
            var span=Timing(d.cut,w);
            float before=d.age;
            d.age+=dt;
            if(d.cut==Cut.Plunge && !h.ground && !d.sent && d.age>=span.start*.68f && d.hover<.57f)
            {
                d.age=span.start*.68f;d.hover+=dt;
                return;
            }
            if(d.winding && !d.sent && d.age>=span.start)
            {
                d.cut=Cut.Draw;
                d.age-=span.start;
                d.charge=0;
                return;
            }
            if(span.Cross(before,d.age))Connect(i,h,d,span,before);
            if(d.age>=span.total)d.cut=Cut.Idle;
        }

        void Connect(int i,Hunter h,Duel d,StrokeTime span,float before)
        {
            int w=d.strike;
            float u=span.Flow(before),v=span.Flow(d.age);
            if(d.cut==Cut.Cast || Missile(w) || !Swing(d.cut))
            {
                if(span.step>0)
                    game.Move(i,Direction(d.aim)*(span.step*(SmoothStep(0,1,v)-SmoothStep(0,1,u))));
            }
            if(!Swing(d.cut))return;
            float raw=span.force*Power(h)*(d.cut==Cut.Crush?.66f+.81f*d.charge:1);
            if(d.cut==Cut.Cast)
            {
                if(!d.sent)Cast(i,raw);
            }
            else if(Missile(w))
            {
                if(!d.sent)Loose(i,raw);
            }
            else Sweep(i,u,v,raw,span);
            d.sent=true;
            d.chain=.61f;
        }
    }
}
