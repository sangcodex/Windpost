using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.NightWatch;

namespace Windpost
{
    public sealed partial class BayGame
    {
        static float FaceVisitor(Hunter actor,QuayEnemy foe)=>Atan2(foe.pos.x-actor.pos.x,foe.pos.z-actor.pos.z)*Rad2Deg;

        void FrameVisitor(int k,QuayEnemy e,float elevation=22)
        {
            hunt.CameraYaw=FaceVisitor(Traveler,e)+13;
            hunt.CameraPitch=elevation;
        }

        float WatchPoseError(int k,QuayEnemy e)
        {
            var p=WatchPose.Read(k,e);
            float Distance(string name,Vector3 local)=>
                Vector3.Distance(WatchPose.Place(e,local),hunt.Combat.VisitorJoint(k,name).position);
            float difference=Distance("Core",p.core);
            if(e.armor>0)difference=Max(difference,Distance(k==7?"Shield":"Carapace",p.guard));
            if(k==8)difference=Max(difference,Distance("TipL",p.left));
            return Max(difference,Distance(k==7?"HookTip":k==8?"TipR":"Sting",p.right));
        }

        // Normal commands only. The partner uses the ranged weapon while the host closes in.
        HuntInput FaceWatch(int k,QuayEnemy e,bool active)
        {
            var h=Traveler;
            int seat=hunt.Local;
            var d=hunt.State.fight.duel[seat];
            float yaw=FaceVisitor(h,e);
            var cmd=new HuntInput{yaw=yaw};
            var to=(e.pos-h.pos).Flat();
            float gap=to.magnitude;
            bool ranged=Missile(h.weapon);
            if(active && e.wind>0 && e.armor>0 && d.lasso<=0)cmd.cable=true;
            if(!active || h.hp<=0)return cmd;
            if(h.hp<49 && h.supplies>0)cmd.heal=true;
            float close=ranged?4.5f:h.weapon==Twins?1.03f:1.33f;
            if(gap>close)cmd.move=to.normalized;
            if(hunt.Combat.CanFinish(seat))cmd.interact=true;
            else if(d.cut==Cut.Idle)
            {
                if(d.cool<=0 && h.role==2)cmd.skill=true;
                else if(gap<close+.16f)cmd.attack=true;
            }
            return cmd;
        }

        IEnumerator HuntThreatProof()
        {
            Check(Trial && Has("--hunt-threat"),"Isolated player required");
            Time.captureFramerate=60;
            Tap("hunt");
            yield return Wait(3);
            hunt.Select(0);
            hunt.Begin(false,false,false);
            yield return Wait(18);
            int failures=new HuntThreatChecks(hunt).Run();
            void Expect(bool pass,string note)
            {
                if(pass)return;
                failures++;
                Debug.LogWarning("THREAT_PLAY_MISS "+note);
            }
            var s=hunt.State;
            s.stage=6;
            s.time=228;
            s.fight.enemies[0].hp=0;
            var field=hunt.World.field;
            var w=s.fight.watch;
            hunt.Warp(0,field.Place(new Vector2(10.14f,-17.66f)));
            hunt.CameraYaw=-89;
            hunt.CameraPitch=23;
            yield return Wait(9);
            Expect(!w.open,"stage gate");
            hunt.Story(7);
            var edge=Lamp+new Vector2(-1.12f,.45f);
            var path=new[]{new Vector2(-5.1f,-17.65f),edge};
            foreach(var goal in path)
            {
                for(int n=0;n<310;n++)
                {
                    var line=goal-Traveler.pos.Flat();
                    if(line.magnitude<.13f)break;
                    hunt.Driven=new HuntInput{move=line.normalized};
                    if(n==133)yield return Still("00-landfall",1);
                    yield return Wait(1);
                }
            }
            hunt.Driven=default;
            hunt.CameraYaw=191;
            hunt.CameraPitch=24;
            Debug.Log($"THREAT_WALK to={Traveler.pos} gap={(edge-Traveler.pos.Flat()).magnitude:F3} hp={Traveler.hp}");
            yield return Still("01-lamp",31);
            Expect(w.open && !w.Awake && hunt.Prompt==hunt.T("watch.open"),"lamp prompt "+hunt.Prompt);
            int ore=Traveler.ore;
            PlugIn();
            yield return Stroke(Key.E);
            yield return Stroke(Key.G);
            Unplug();
            Expect(w.Joined(0) && Traveler.recorded,"keyboard entry and echo");
            int seen=0;
            bool echoed=false;
            float maxError=0,bladeError=0;
            int cuts=0;
            int frames=0;
            for(int round=0;round<3;round++)
            {
                for(int j=0;j<190 && !w.Playing;j++)yield return Wait(1);
                if(!w.Playing){Expect(false,"no next visitor "+round);break;}
                int k=w.Singer;
                var e=s.fight.enemies[k];
                bool warning=false,disarmed=false,hit=false;
                seen|=1<<k;
                float began=s.time;
                Debug.Log($"THREAT_START visitor={k} hp={e.hp} at={e.pos} hero={Traveler.pos}");
                while(w.Playing && s.time-began<28 && Traveler.hp>0)
                {
                    FrameVisitor(k,e);
                    if(e.hp>0)
                    {
                        maxError=Max(maxError,WatchPoseError(k,e));
                        var duel=s.fight.duel[0];
                        if(Swing(duel.cut) && duel.cut!=Cut.Cast && duel.tilt!=0)
                        {
                            var span=Timing(duel.cut,duel.strike);
                            if(duel.age>=span.start && duel.age<=span.end)
                            {
                                Blade(duel.cut,duel.strike,span.Flow(duel.age),out var grip,out var tip,false,duel.tilt);
                                var facing=Quaternion.Euler(0,duel.aim,0);
                                var actual=hunt.Combat.Stance(0).Held(duel.strike,false);
                                var swordTip=actual.position+actual.up*Length[duel.strike];
                                bladeError=Max(bladeError,Vector3.Distance(swordTip,Traveler.pos+facing*tip));
                                bladeError=Max(bladeError,Vector3.Distance(actual.position,Traveler.pos+facing*grip));
                                cuts++;
                            }
                        }
                        frames++;
                    }
                    if(!warning && e.wind>.13f && e.wind<Foes[k].prepare*.69f)
                    {
                        warning=true;
                        yield return Still("02-raise-"+k,1);
                        if(e.armor>0)
                        {
                            if(k==7)
                            {
                                float before=e.wind;
                                hunt.Driven=default;
                                hunt.Leave();
                                yield return Wait(9);
                                Tap("hunt");
                                hunt.Begin(true,false,false);
                                // The brief input guard on loading also suppresses a cable key press.
                                yield return Wait(16);
                                s=hunt.State;
                                w=s.fight.watch;
                                e=s.fight.enemies[k];
                                Expect(w.Playing && w.Singer==k && e.wind>0 && e.wind<=before &&
                                    e.armor>0 && w.stamps[0].credit==0,"raised hook changed on reload");
                                Debug.Log($"THREAT_RESUME visitor={w.Singer} wind={before:F3}/{e.wind:F3} armor={e.armor}");
                            }
                            hunt.CameraYaw=FaceVisitor(Traveler,e);
                            PlugIn();
                            yield return Stroke(Key.X);
                            Unplug();
                            disarmed=e.armor<=0 && e.exposed>0;
                            yield return Still("03-release-"+k,5);
                        }
                        else
                        {
                            yield return Wait(Clamp(RoundToInt(e.wind*60)+8,1,70));
                            yield return Still("03-lightning-"+k,1);
                            yield return Wait(13);
                            PlugIn();
                            yield return Stroke(Key.G);
                            Unplug();
                            var origin=Traveler.pos;
                            for(int beat=0;beat<285 && e.exposed<=0;beat++)
                            {
                                FrameVisitor(k,e);
                                var gap=(Traveler.pos-origin).Flat().magnitude;
                                hunt.Driven=new HuntInput{move=gap<2.23f?new Vector2(-.91f,-.39f):default};
                                yield return Wait(1);
                            }
                            hunt.Driven=default;
                            echoed=e.exposed>0 && !Traveler.recorded;
                            yield return Still("03-second-footstep",1);
                            Debug.Log($"THREAT_ECHO play={echoed} print={origin} landed={e.web} at={Traveler.pos} exposure={e.exposed:F3}");
                        }
                    }
                    hunt.Driven=FaceWatch(k,e,warning || s.time-began>5);
                    if(!hit && e.hits>0)
                    {
                        hit=true;
                        yield return Still("04-contact-"+k,2);
                    }
                    if(frames%240==0)Debug.Log($"THREAT_TRACK k={k} hp={e.hp} gap={Vector3.Distance(e.pos,Traveler.pos)} actor={Traveler.pos} at={e.pos} cue={s.fight.duel[0].cut}");
                    yield return Wait(1);
                }
                hunt.Driven=default;
                Expect(!w.Playing && e.hp==0 && warning && (k==9 || disarmed),"unfinished visitor "+k);
                Debug.Log($"THREAT_END visitor={k} dt={s.time-began:F3} hp={e.hp} hits={e.hits} actor={Traveler.hp} exposed={disarmed} credit={w.stamps[0].credit}");
                if(e.hp>0)break;
            }
            Debug.Log($"THREAT_RIG frames={frames} jointError={maxError:F6} cuts={cuts} bladeError={bladeError:F6} tours={w.tours}");
            Expect(seen==(1<<7|1<<8|1<<9) && echoed && maxError<.001f && cuts>=10 && bladeError<.009f && w.tours==1 && w.stamps[0].credit==1 &&
                Traveler.ore==ore,"incomplete watch or rig drift");
            if(w.tours==1)
            {
                for(int i=0;i<320 && (Traveler.pos.Flat()-Lamp).sqrMagnitude>1;i++)
                {
                    hunt.Driven=new HuntInput{move=(Lamp-Traveler.pos.Flat()).normalized};
                    yield return Wait(1);
                }
                hunt.Driven=default;
                hunt.CameraPitch=28;
                hunt.CameraYaw=161;
                yield return Still("05-home",34);
                hunt.Leave();
                yield return Wait(9);
                Tap("hunt");
                hunt.Begin(true,false,false);
                yield return Wait(13);
                w=hunt.State.fight.watch;
                Expect(w.tours==1 && w.stamps[0].credit==1 && !w.Awake && Traveler.ore==ore,"claim lost on reload");
                hunt.CameraYaw=166;
                hunt.CameraPitch=29;
                PlugIn();
                yield return Stroke(Key.E);
                yield return Still("06-stamp",18);
                yield return Stroke(Key.E);
                Unplug();
                Expect(Traveler.ore==ore+2 && w.stamps[0].Signed(0) && w.stamps[0].credit==0 && !w.Awake,"award count");
                Expect(hunt.Save() && hunt.State.Valid(),"save the stamp");
                Debug.Log($"THREAT_STAMP mask={w.stamps[0].tools} ore={Traveler.ore-ore} credit={w.stamps[0].credit}");
                yield return RepeatWatch();
                Expect(hunt.State.fight.watch.tours==1 && hunt.State.fight.watch.stamps[0].credit==0 &&
                    !hunt.State.fight.watch.Awake && Traveler.ore==ore+2,"withdrawal and replay");
            }
            Check(failures==0,"Night watch failures "+failures);
            Debug.Log("THREAT_OK single=1 keyboard=1 reload=2");
        }

        IEnumerator RepeatWatch()
        {
            var w=hunt.State.fight.watch;
            var d=hunt.State.fight.duel[0];
            // Keep time in the real player loop, without sleeping through a simulated tide change.
            for(int n=0;n<1200 && w.pause>0;n++)yield return Wait(1);
            hunt.Driven=new HuntInput{interact=true};
            yield return Wait(72);
            Check(w.Playing,"Patrol did not reopen");
            int singer=w.Singer;
            var foe=hunt.State.fight.enemies[singer];
            for(int n=0;n<780 && d.ward<=0 && w.Singer==singer;n++)
            {
                FrameVisitor(singer,foe);
                hunt.Driven=FaceWatch(singer,foe,true);
                hunt.Driven.cable=false;
                yield return Wait(1);
            }
            hunt.Driven=default;
            Debug.Log($"THREAT_REPEAT first={singer} cuts={foe.hits} guard={d.ward:F3} hp={Traveler.hp}");
            Check(d.ward>0 && foe.hits>=3,"Missing ward on return");
            yield return Still("07-shelter",7);
            var away=new Vector2(-5.97f,-16.97f);
            for(int n=0;n<420 && w.leave<=0;n++)
            {
                hunt.Driven=new HuntInput{move=(away-Traveler.pos.Flat()).normalized,sprint=true};
                yield return Wait(1);
            }
            hunt.Driven=default;
            yield return Still("08-withdraw",8);
            yield return Wait(290);
            Debug.Log($"THREAT_WITHDRAW at={Traveler.pos} stamp={w.stamps[0].tools} tours={w.tours} active={w.Awake}");
        }
    }
}
