using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.NightWatch;

namespace Windpost
{
    sealed partial class HuntThreatChecks
    {
        void Tide()
        {
            for(int wet=0;wet<2;wet++)
            {
                Ready(60,9,0,2);
                hero.wet=wet;
                Tick();
                Expect(e.wind>0 && e.biting==(wet==1),"charged water");
                var foam=e.web;
                game.Warp(0,FloorAt(foam.x+1.57f,foam.z));
                Pass(1.37f);
                Expect(foam==e.web && (hero.hp<100)==(wet==1),"electrical footprint");
            }
        }

        void Strides()
        {
            Ready(60,7);
            watch.keepers=0;
            watch.open=false;
            e.hp=0;
            game.Warp(0,FloorAt(-4.42f,-17.83f));
            float closest=99,water=0;
            int outside=0;
            var strides=new float[3];
            var last=new Vector3[3];
            for(int n=0;n<60*92;n++)
            {
                Tick();
                for(int j=0;j<3;j++)
                {
                    var actor=state.fight.enemies[First+j];
                    var at=actor.pos;
                    if(n>0)strides[j]+=Vector3.Distance(at,last[j]);
                    last[j]=at;
                    if(!HuntCombat.OnRidge(at.Flat()))outside++;
                    if(j==1)water=Max(water,game.Tides.Level(at.Flat())-game.World.field.Height(at.Flat()));
                    for(int m=0;m<j;m++)
                        closest=Min(closest,(at-last[m]).Flat().magnitude);
                }
            }
            Debug.Log($"THREAT_ROUTE samples={60*92} guard={strides[0]:F2} claw={strides[1]:F2} veil={strides[2]:F2} closest={closest:F3} water={water:F3} outside={outside}");
            Expect(outside==0 && closest>.61f && water>.11f && strides[0]>9 && strides[1]>9 &&
                strides[2]>9 && !watch.Awake && hero.hp==100,"patrol continuity");
        }

        void Record()
        {
            Ready(60,7,Twins,1.18f);
            state.guestKnown=true;
            var friend=state.players[1]=Hunter.Start(1,1);
            friend.pos=FloorAt(-5.4f,-20);
            var stamp=watch.stamps[0];
            stamp.tools=1<<Twins;
            watch.keepers=3;
            e.hp=1400;
            for(int n=1;n<=3;n++)
            {
                e.pos=FloorAt(-7,-21);
                game.Warp(0,FloorAt(-7,-19.9f));
                d.Interrupt();
                e.stun=2;
                hero.yaw=180;
                int before=e.hits;
                Tick(new HuntInput{attack=true,yaw=180});
                Pass(.71f);
                Expect(e.hits>before && stamp.beats==n%3 && (d.ward>0)==(n==3),"one beat for both hands "+n);
            }
            Debug.Log($"THREAT_RHYTHM host={d.ward:F6} ally={state.fight.duel[1].ward:F6} motion={d.series} contacts={e.hits}");
            Expect(state.fight.duel[1].ward>0 && state.fight.duel[1].ward==d.ward,"shared guard");
            Pass(1.9f);
            Expect(d.ward<=0 && state.fight.duel[1].ward<=0,"guard timeout");

            Ready(60,7,Bow);
            stamp=watch.stamps[0];
            stamp.tools=1<<Bow;
            for(int n=1;n<=3;n++)
            {
                var bolt=state.fight.bolts[n];
                bolt.pos=WatchPose.Core(7,e)+Vector3.forward*.71f;
                bolt.time=.78f;
                bolt.weapon=Bow;
                bolt.velocity=Vector3.back*19;
                bolt.damage=3;
                Pass(.086f);
                Expect(stamp.beats==n%3 && (d.ward>0)==(n==3),"independent flights "+n);
            }
            Expect(e.hits==3 && d.ward>0 && state.fight.Valid(),"in-flight serial collisions");
        }

        void Exchange()
        {
            Ready(60,8);
            watch.verse=2;
            watch.lead=2;
            e.hp=1;
            e.burning=1;
            e.cinderOwner=0;
            int ore=hero.ore;
            Pass(.42f);
            var stamp=watch.stamps[0];
            int lead=watch.lead;
            Expect(watch.tours==1 && !watch.Awake && stamp.credit==1 && hero.ore==ore,"cinder ending");
            game.Warp(0,game.World.field.Place(Lamp+Vector2.up*.79f));
            hero.ore=HuntState.MaxStock-1;
            Expect(game.Combat.RingIn(0) && stamp.credit==1 && !stamp.Signed(hero.weapon) &&
                hero.ore==HuntState.MaxStock-1 && hero.notice=="watch.full","store deferred for space");
            hero.ore=ore;
            Expect(game.Combat.RingIn(0) && hero.ore==ore+2 && stamp.Signed(hero.weapon) && stamp.credit==0,
                "take stamp");
            Expect(game.Combat.RingIn(0) && hero.ore==ore+2 && !watch.Awake,"rapid second use");
            Pass(18.1f);
            Expect(watch.pause<=0 && watch.open && game.Combat.RingIn(0) && watch.Awake,"second patrol");
            int next=watch.lead;
            Pass(1.2f);
            Expect(watch.Playing && state.fight.enemies[watch.Singer].hp>0 && stamp.Signed(hero.weapon),"fresh wave");
            Debug.Log($"THREAT_REPLAY previous={lead} next={next} active={watch.Singer} marks={stamp.tools}");
        }
    }
}
