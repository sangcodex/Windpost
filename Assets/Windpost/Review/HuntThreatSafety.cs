using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.NightWatch;
using Clock=System.Diagnostics.Stopwatch;

namespace Windpost
{
    sealed partial class HuntThreatChecks
    {
        void BeyondCoast()
        {
            foreach(int weapon in new[]{Bow,Staff})
            foreach(int side in new[]{-1,1})
            {
                Ready(60,8,weapon);
                watch.open=false;watch.keepers=0;e.hp=0;
                var point=new Vector3(128*side,1.2f,-128*side);
                // The extension's movement adapter lives outside Combat. Disable the
                // scene motor here and test a stationary shot at the new ocean corner.
                hero.active=false;
                game.Warp(0,point);
                hero.active=true;hero.role=weapon;
                const float yaw=-45;
                Tick(new HuntInput{attack=true,yaw=yaw,freeAim=true});
                Pass(.38f);
                var bolt=state.fight.bolts[0];
                Expect(bolt.time>0 && (bolt.pos-point).sqrMagnitude>1 && state.fight.Valid(),"offshore shot");
                Pass(.84f);
                Tick(new HuntInput{skill=true,yaw=yaw});
                Pass(1.25f);
                Expect(d.casts==1 && d.cool>0 && d.launchedAt==point && d.cut==Cut.Idle &&
                    state.fight.Valid() && !watch.open,"offshore cast");
                game.Warp(0,new Vector3(0,1.2f,16));
                Tick();
                Expect(state.fight.Valid() && !watch.Awake,"peaceful return");
            }
        }

        void Boundary()
        {
            Ready(60,7);
            watch.open=false;watch.keepers=0;e.hp=0;
            game.Warp(0,game.World.field.Place(Lamp+Vector2.up*.89f));
            state.stage=6;
            Tick();
            Expect(!watch.open && !game.Combat.RingIn(0),"early unlock");
            state.stage=7;
            Tick();
            e=state.fight.enemies[7];
            Vector3 start=e.pos;
            Pass(1.3f);
            Expect(watch.open && !watch.Awake && (e.pos-start).sqrMagnitude>.04f,"observe patrol");
            Expect(!game.Combat.Cable(0,180) && hero.hp==100,"friendly visitor");
            hero.pos=game.World.field.Place(Lamp+Vector2.up*1.36f);
            Expect(!game.Combat.ListenAtLamp(hero) && !game.Combat.RingIn(0) && !watch.Awake,"outside the ridge");
            game.Warp(0,game.World.field.Place(Lamp+Vector2.up*.89f));
            state.guestKnown=true;
            state.players[1].active=true;
            game.Warp(1,game.World.field.Place(Lamp-Vector2.right*.95f));
            Expect(game.Combat.RingIn(1) && !watch.Awake,"guest activated watch");
            Expect(game.Combat.RingIn(0) && watch.Awake && !watch.Joined(1),"host ring");
            Pass(1.34f);
            e=state.fight.enemies[watch.Singer];
            var partner=state.players[1];
            partner.yaw=Atan2(e.pos.x-partner.pos.x,e.pos.z-partner.pos.z)*Rad2Deg;
            float hp=e.hp;
            input[1]=new HuntInput{skill=true,yaw=partner.yaw};
            Tick();
            input[1]=default;
            Pass(.63f);
            Expect(e.hp==hp && !game.Combat.Cable(1,partner.yaw),"spectator interception");
            Expect(game.Combat.RingIn(1) && watch.Joined(1),"second ring");
            game.Warp(0,FloorAt(0,17));
            partner.boat=true;
            var pos=partner.pos;
            Pass(4.72f);
            Expect(!watch.Awake && watch.tours==0 && partner.hp==100 && partner.pos==pos &&
                watch.stamps[1].credit==0,"intrusion or partial reward");

            Ready(60,8);
            var pillar=new Wharf{type=Works.OakPillar,at=e.pos.Flat(),id=1};
            state.tide.works.Add(pillar);
            state.tide.Changed();
            Tick();
            Expect(!watch.Awake && !watch.open && state.tide.works.Count==1 && pillar.at==e.pos.Flat(),"new construction");
            state.tide.works.Clear();state.tide.Changed();
            Pass(6.1f);
            Expect(watch.open && !watch.Awake && watch.tours==0,"reopen after construction");
            state.tide.boat=Foes[7].home.Flat();
            Tick();
            Expect(!watch.open,"vessel priority");
        }

        void Path()
        {
            Ready(60,7);
            var post=FloorAt(-6.67f,-20.83f);
            var w=new Wharf{type=Works.OakPillar,id=1,at=post.Flat()};
            state.tide.works.Add(w);
            state.tide.Changed();
            var obstruction=new GameObject("Isolated watch bollard");
            try
            {
                obstruction.transform.position=post+Vector3.up*1.53f;
                obstruction.AddComponent<BoxCollider>().size=new Vector3(.63f,3.36f,.63f);
                Physics.SyncTransforms();
                e.pos=FloorAt(-8.97f,-20.83f);
                game.Warp(0,FloorAt(-4.47f,-20.83f));
                float closest=99,side=0;
                int frames=0;
                while(frames++<420 && e.wind<=0 && watch.Awake)
                {
                    Tick();
                    closest=Min(closest,w.Distance(e.pos.Flat()));
                    side=Max(side,Abs(e.pos.z-post.z));
                }
                Debug.Log($"THREAT_PATH ticks={frames} closest={closest:F3} side={side:F3} end={e.pos} wind={e.wind:F2}");
                Expect(e.wind>0 && side>.93f && closest>=.82f && hero.hp==100,"blocked lane");
                Ready(60,7);
                obstruction.GetComponent<BoxCollider>().size=new Vector3(.83f,5,18);
                Physics.SyncTransforms();
                e.pos=FloorAt(-8.97f,-20.83f);
                game.Warp(0,FloorAt(-4.47f,-20.83f));
                Pass(8.1f);
                Debug.Log($"THREAT_FENCE live={watch.Awake} notice={hero.notice} hp={hero.hp}");
                Expect(!watch.Awake && hero.hp==100 && watch.stamps[0].credit==0 && hero.notice=="watch.blocked",
                    "infinite pursuit behind wall");
            }
            finally
            {
                obstruction.SetActive(false);
                UnityEngine.Object.Destroy(obstruction);
                Physics.SyncTransforms();
            }
        }

        void Signals(int k)
        {
            Ready(60,k,0,1);
            Tick();
            var core=WatchPose.Core(k,e);
            bool locked=game.Combat.Sight(0,180,out var aim);
            Expect(locked && (core-aim).sqrMagnitude<.0001f,"sight");
            if(k!=9)
            {
                Expect(e.wind>0 && game.Combat.Cable(0,180) && e.armor==0 && e.exposed>0 &&
                    e.wind<=0 && d.effect==Impact.Break,"armor release");
                Expect(!game.Combat.Cable(0,180),"double cable");
            }
            var ray=WatchPose.Core(k,e);
            // The shell covers the dorsal core. A horizontal shot should meet the snout first.
            var offset=k==8?Vector3.up:Vector3.forward;
            bool struck=HuntCombat.TouchBeast(k,e,ray+offset*2,ray,out var hit);
            Expect(struck && WatchPose.Weak(k,e,hit),$"heart {ray} hit {hit}");
            game.Combat.Echo(hero.pos,0);
            Expect(e.wind==0 && e.hear>0 && e.lure==hero.pos,"resonance");
            Expect(state.fight.Valid(),"signal validation");
        }

        void ReplyToEcho(int rate,int k)
        {
            Ready(rate,k,0,1);
            Tick();
            var print=hero.pos;
            game.Combat.Echo(print,0);
            game.Warp(0,FloorAt(-9.66f,-21.13f));
            Tick();
            game.Combat.Echo(hero.pos,0);
            Expect(e.lure==print && e.wind>0,"decoy replaced");
            Pass(Foes[k].prepare+WatchPose.Span(k)+.16f);
            Expect(e.stun>0 && e.exposed>0 && hero.hp==100 && e.hear<=0 && hero.notice=="watch.miss",
                "missed signal did not create a counter window");
        }

        void Timing()
        {
            Ready(60,7);
            watch.open=false;watch.keepers=0;e.hp=0;
            state.stage=3;
            game.Warp(0,FloorAt(0,16));
            Budget("story");
            state.stage=7;
            game.Warp(0,FloorAt(-6,-19.7f));
            Budget("ridge");
            Ready(60,7);
            Budget("guard");
        }

        void Budget(string profile)
        {
            const int Samples=1080;
            var times=new long[Samples];
            var block=new HuntInput{block=true,yaw=180};
            for(int i=0;i<127;i++)Tick(block);
            Clock.GetTimestamp();
            long bytes=GC.GetAllocatedBytesForCurrentThread();
            long total=0;
            for(int i=0;i<Samples;i++)
            {
                if(i%30==0)hero.hp=100;
                long instant=Clock.GetTimestamp();
                Tick(block);
                total+=times[i]=Clock.GetTimestamp()-instant;
            }
            bytes=GC.GetAllocatedBytesForCurrentThread()-bytes;
            Array.Sort(times);
            double ms=1000d/Clock.Frequency;
            Debug.Log($"THREAT_CPU {profile} n={Samples} meanMs={ms*total/Samples:F4} p95Ms={ms*times[Samples*95/100]:F4} maxMs={ms*times[Samples-1]:F4} gc={bytes} awake={watch.Awake}");
        }
    }
}
