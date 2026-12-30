using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // The real controller, quay colliders, timing and target volumes, advanced
    // at controlled input intervals. Each scene has an independent fight.
    sealed class HuntStrikeChecks
    {
        readonly HuntGame game;
        readonly HuntInput[] input=new HuntInput[2];
        Duel hand;
        Hunter hero;
        QuayEnemy crab,rack;
        int rate,checks,errors;
        float dt;

        internal HuntStrikeChecks(HuntGame current)=>game=current;

        void Expect(bool condition,string detail)
        {
            checks++;
            if(condition)return;
            errors++;
            Debug.LogWarning($"STRIKE_MISS hz={rate} w={hero.weapon} {detail} phase={hand.cut} t={hand.age:F4}");
        }

        void Reset(int hz,int weapon,float gap,bool training=false)
        {
            rate=hz;
            dt=1f/rate;
            var s=game.State=new HuntState();
            hero=s.players[0];
            hero.weapon=weapon;
            hero.ground=true;
            hand=s.fight.duel[0];
            crab=s.fight.enemies[0];
            rack=s.fight.enemies[1];
            input[0]=input[1]=default;
            game.Warp(0,(training?rack:crab).pos+Vector3.forward*gap);
        }

        void Tick(HuntInput command=default)
        {
            input[0]=command;
            game.Combat.Step(dt,input);
        }

        void Hold(int frames,float yaw=180,bool manual=false)
        {
            hero.yaw=yaw;
            for(int i=0;i<frames;i++)Tick(new HuntInput{attack=i==0,held=true,yaw=yaw,freeAim=manual});
        }

        void Pass(float seconds,HuntInput command=default)
        {
            for(int j=0;j<RoundToInt(rate*seconds);j++)Tick(command);
        }

        void CheckTiming(int hz,int frames)
        {
            Reset(hz,0,1.27f);
            Hold(frames);
            Tick(new HuntInput{release=true,yaw=180});
            var action=hand.cut;
            Pass(.84f);
            Debug.Log($"STRIKE_EDGE hz={rate} held={frames*dt:F6} action={action} armor={crab.armor:F3} hp={hero.hp:F3}");
            Expect(action==Cut.Slash && crab.hits==1 && Abs(crab.armor-25.88f)<.02f && hero.hp<100,"early charge");
        }

        void Missiles(int hz,int weapon)
        {
            Reset(hz,weapon,3.5f,true);
            var foot=hero.pos;
            Hold(hz,135);
            int frames=RoundToInt(rate*.05f);
            for(int i=1;i<=frames;i++)
                Tick(new HuntInput{held=true,yaw=135+45*i/(float)frames});
            bool lockOn=game.Combat.Sight(0,180,out var at);
            Tick(new HuntInput{release=true,yaw=180});
            Pass(.81f,new HuntInput{yaw=180});
            Debug.Log($"STRIKE_PAN hz={rate} w={weapon} lock={lockOn} at={at:F2} yaw={hand.aim:F2} hits={rack.hits}");
            var target=rack.pos+new Vector3(0,.953f,.405f);
            Expect(lockOn && Vector3.Distance(at,target)<.002f && rack.hits==1,"reticle missed");

            float lunge=(hero.pos-foot).Flat().magnitude;
            if(hz==60)Debug.Log($"STRIKE_PLANT w={weapon} forward={lunge:F4}");
            Expect(lunge<.005f,"ranged release moved feet");

            Reset(hz,weapon,3.5f,true);
            Hold(hz,180,true);
            Tick(new HuntInput{release=true,yaw=180,freeAim=true});
            Pass(.82f,new HuntInput{yaw=180,elevation=12,freeAim=true});
            Expect(rack.hits==1,"late elevation changed launch");
        }

        void Practice(int hz,int weapon)
        {
            Reset(hz,weapon,1.26f,true);
            float last=0;
            for(int j=0;j<9*hz;j++)
            {
                int old=rack.hits,frame=j%(hz/5);
                Tick(new HuntInput{yaw=180,attack=frame==0,held=frame==0,release=frame==1});
                if(rack.hits!=old)last=(j+1)*dt;
            }
            float gap=(hero.pos-rack.pos).Flat().magnitude;
            Debug.Log($"STRIKE_PRACTICE hz={hz} w={weapon} hits={rack.hits} swings={hand.series} last={last:F3} gap={gap:F3}");
            Expect(last>8 && gap>.52f && gap<1.4f && hero.gear.edge[weapon]==100,"lost training contact");
        }

        void HeldDefense(int hz,int weapon)
        {
            Reset(hz,weapon,1.24f);
            for(int j=0;j<hz && (crab.wind<=0 || crab.wind>.156f);j++)
                Tick(new HuntInput{yaw=180,block=true,guardTap=j==0});
            Expect(crab.wind>0 && hand.guard<=0 && hand.cut==Cut.Guard,"no guard setup");
            Tick(new HuntInput{yaw=180,block=true,switchWeapon=true});
            Pass(.67f,new HuntInput{yaw=180,block=true});
            Expect(hero.weapon==(weapon+1)%Length.Length && hand.parries==0 &&
                hero.hp<100 && hero.hp>96,"switch refreshed parry or dropped block");
        }

        void Stagger(int hz)
        {
            foreach(int weapon in new[]{0,Twins,Heavy,Spear})
            {
                Reset(hz,weapon,1.16f);
                Tick();
                Expect(crab.wind>0 && game.Combat.Cable(0,180),"cable setup");
                Pass(1.2f);
                Expect(game.Combat.CanFinish(0),"late opening missing");
                Tick(new HuntInput{yaw=180,execute=true});
                Pass(.86f);
                bool finish=hand.effect==Impact.Finish;
                foreach(var trace in hand.previous)finish|=trace.effect==Impact.Finish;
                if(hz==60)Debug.Log($"STRIKE_FINISH w={weapon} hits={crab.hits} effect={hand.effect} trace={finish} life={crab.hp:F3}");
                Expect(crab.hits==1 && finish && crab.exposed<=0,"accepted execution missed");
            }
            Reset(hz,Twins,1.54f);
            Tick();
            Expect(game.Combat.Cable(0,180),"distant cable setup");
            game.Warp(0,crab.pos+Vector3.forward*2.002f);
            bool offered=game.Combat.CanFinish(0);
            if(offered)
            {
                Tick(new HuntInput{yaw=180,execute=true});
                Pass(.9f);
            }
            Expect(!offered || crab.hits==1,"short blades cannot reach offered opening");
        }

        void CheckImpact(int hz)
        {
            Reset(hz,Heavy,1.26f);
            var initial=crab.pos;
            Tick(new HuntInput{attack=true,yaw=180});
            for(int j=0;j<hz && crab.hits==0;j++)Tick();
            var angle=Quaternion.Euler(0,hand.aim,0);
            float phase=Timing(hand.cut,Heavy).Flow(hand.age);
            Blade(hand.cut,Heavy,phase,out var a,out var b);
            bool touch=HuntCombat.TouchBeast(0,crab,hero.pos+angle*a,hero.pos+angle*b,out _);
            float delta=(crab.pos-initial).magnitude;
            Debug.Log($"STRIKE_CONTACT hz={hz} stop={hand.stop:F4} touch={touch} drift={delta:F4}");
            Expect(crab.hits==1 && hand.stop>0 && touch && delta<.002f,"target moved during stop");
            Pass(.29f);
            Expect((crab.pos-initial).magnitude>.42f && game.State.fight.Valid(),"no recoil");
        }

        void Interrupt(int hz)
        {
            Reset(hz,0,1.25f);
            hero.hp=60;
            for(int i=0;i<hz && (crab.wind<=0 || crab.wind>.14f);i++)Tick();
            Tick(new HuntInput{skill=true,yaw=180});
            Pass(.62f);
            Expect(crab.hits==0 && hero.hp<60 && hand.ward==0 && hand.casts==0 && hand.cool==0,"interrupted spell charged");
            Tick(new HuntInput{skill=true,yaw=180});
            Pass(.43f);
            Expect(crab.hits==1 && hand.ward>0 && hand.cool>0 && hand.casts==1,"retry failed");
        }

        void Grove(int hz,int weapon)
        {
            Reset(hz,weapon,1.26f);
            var s=game.State;
            s.time=82;
            s.homeAt=50;
            s.loot=1;
            hero.hp=8;
            var order=new GearOrder{action=GearAction.Engrave,slot=weapon,item=(int)Engraving.Grove};
            Expect(GearRules.Apply(s,0,order,GearPlace.Smith,out _),"engrave");
            var target=s.fight.enemies[2];
            // Hold the tortoise still across clear ground. The nearby crab
            // downs the archer while the marked projectile is in flight.
            target.pos=new Vector3(1.34f,1.2f,16.84f);
            target.stun=1.84f;
            var diff=target.pos-hero.pos;
            hero.yaw=Atan2(diff.x,diff.z)*Rad2Deg;
            for(int j=0;j<2*hz && (crab.wind<=0 || crab.wind>.321f);j++)Tick();
            Tick(new HuntInput{attack=true,yaw=hero.yaw});
            bool down=false,root=false;
            for(int j=0;j<hz*1.4f;j++)
            {
                Tick(new HuntInput{switchWeapon=j==CeilToInt(.3f*hz),yaw=hero.yaw});
                down|=hero.hp<=0;
                root|=target.rooted>0;
            }
            Debug.Log($"STRIKE_GROVE hz={hz} w={weapon} down={down} hits={target.hits} root={root} hp={hero.hp}");
            Expect(down && target.hits==1 && hero.hp==0 && root && hero.gear.edge[weapon]==99,"posthumous healing");
        }

        void ChangeAndCatch(int hz,int weapon)
        {
            Reset(hz,weapon,Missile(weapon)?3.5f:1.22f,true);
            Hold(hz*3);
            Expect(hand.cut==Cut.Draw && hand.charge==1 && rack.hits==0,"fired without release");
            Tick(new HuntInput{switchWeapon=true,held=true,yaw=180});
            Pass(.58f);
            int next=(weapon+1)%Length.Length;
            Expect(hero.weapon==next && hand.cut==Cut.Idle && hand.queued==Intent.None &&
                rack.hits==0 && hand.combo==0 && hand.charge==0,"switched too late");
            var order=new GearOrder{action=GearAction.Wear,slot=weapon,revision=hero.gear.revision};
            Expect(GearRules.Apply(game.State,0,order,GearPlace.Road,out _) &&
                !GearRules.Apply(game.State,0,order,GearPlace.Road,out _) && hero.weapon==weapon,
                "repeated gear order");
            Hold(hz);
            Tick(new HuntInput{block=true,held=true,guardTap=true,yaw=180});
            Expect(hand.cut==Cut.Guard && hand.guard>0,"guard did not cancel draw");
            Pass(.6f,new HuntInput{block=true,yaw=180});
            Expect(rack.hits==0 && hand.guard==0 && hand.cut==Cut.Guard,"ghost strike during block");

            Reset(hz,weapon,1.16f);
            for(int i=0;i<hz && (crab.wind<=0 || crab.wind>.13f);i++)Tick();
            Tick(new HuntInput{guardTap=true,block=true,yaw=180});
            Pass(.19f,new HuntInput{block=true,yaw=180});
            Expect(hand.parries==1 && hero.hp==100 && hand.grace>0,"fresh guard failed");
            Tick(new HuntInput{attack=true,yaw=180});
            Pass(.92f);
            Expect(crab.hits==1 && rack.hits==0 && hand.series==1 && hero.gear.edge[weapon]==99,
                "counter hit missing");
        }

        void WindInterrupt(int hz,int weapon)
        {
            Reset(hz,weapon,1.22f);
            Hold(RoundToInt(.85f*hz));
            Tick(new HuntInput{release=true,yaw=180});
            Pass(.72f);
            Expect(hand.cut==Cut.Idle && hero.hp<100 && crab.hits==0 && hero.gear.edge[weapon]==100,
                "injury did not cancel draw");

            Reset(hz,weapon,Missile(weapon)?4:1.31f,true);
            Hold(hz);
            Tick(new HuntInput{dodge=true,release=true,move=Vector2.left,yaw=180});
            Pass(1.2f);
            Expect(hand.dodges==1 && hand.cut==Cut.Idle && rack.hits==0,"dodge and release conflict");

            Reset(hz,weapon,Missile(weapon)?3.5f:1.27f,true);
            Hold(hz);
            Tick();
            Pass(1.2f);
            Expect(hand.cut==Cut.Idle && rack.hits==0,"missing release treated as click");
        }

        void HoldRune(int hz,int weapon)
        {
            Reset(hz,weapon,1.59f,true);
            hero.hp=64;
            Hold(hz);
            Tick(new HuntInput{skill=true,held=true,yaw=180});
            Expect(hand.cut==Cut.Cast && hand.cool==0 && hand.casts==0,"rune did not replace charge");
            Pass(.43f);
            Expect(rack.hits==1 && hand.ward>0 && hero.hp==76 && hand.cool>0 && hand.casts==1 &&
                Abs(hand.trainingTotal-36)<.0001f && hand.stop==0,"rune lost its own timing");
            Tick(new HuntInput{skill=true,yaw=180});
            Pass(1.5f);
            Expect(hand.casts==1 && rack.hits==1 && hand.cool>0 && hero.gear.edge[weapon]==100,"repeat during cooldown");
        }

        // The broadside lane is a controlled fixture. Between launch and
        // arrival the archer takes a step and changes weapons using F.
        void Broadside(int hz,int weapon,bool full)
        {
            Reset(hz,weapon,1.26f);
            crab.hp=0;
            var s=game.State;
            var shell=s.fight.enemies[2];
            shell.pos=new Vector3(0,1.2f,8.15f);
            shell.stun=4;
            var at=shell.pos;
            game.Warp(0,new Vector3(0,1.2f,16.88f));
            hero.yaw=180;
            if(full)
            {
                Hold(CeilToInt(1.33f*hz));
                Tick(new HuntInput{release=true,yaw=180});
            }
            else
            {
                s.time=82;
                s.homeAt=50;
                s.loot=1;
                hero.hp=61;
                var mark=new GearOrder{action=GearAction.Engrave,slot=weapon,item=(int)Engraving.Grove};
                Expect(GearRules.Apply(s,0,mark,GearPlace.Smith,out _),"mark setup");
                Tick(new HuntInput{attack=true,yaw=180});
            }
            var arrow=s.fight.bolts[0];
            for(int i=0;i<hz && arrow.time<=0;i++)Tick(new HuntInput{yaw=180});
            Expect(arrow.time>0 && shell.hits==0,"no broadside projectile");
            bool changed=false;
            for(int i=0;i<hz && shell.hits==0;i++)
            {
                game.Move(0,Vector3.right*(3.4f*dt));
                Tick(new HuntInput{switchWeapon=!full && i==CeilToInt(.134f*hz),yaw=90});
                changed|=hero.weapon!=weapon && arrow.time>0;
            }
            Pass(.21f);
            var impulse=shell.pos-at;
            Debug.Log($"STRIKE_RANGE hz={hz} w={weapon} full={full} switch={changed} hits={shell.hits} armor={shell.armor:F3} delta={impulse:F4}");
            Expect(shell.hits==1 && hero.gear.edge[weapon]==99 && Abs(impulse.x)<.018f,
                "impact direction or durability followed current owner");
            if(full)
            {
                float armor=weapon==Bow?41.03f:63.08f;
                float push=weapon==Staff?.39f:.084f;
                Expect(Abs(shell.armor-armor)<.02f && Abs(impulse.z+push)<.005f,"full-draw properties lost");
            }
            else Expect(changed && hero.gear.edge[hero.weapon]==100 && hero.hp==65 && shell.rooted>0,
                "engraving or owner lost on switch");
        }

        void StrikeContinuity(int hz,int weapon)
        {
            Reset(hz,weapon,1.26f,true);
            hero.yaw=180;
            Tick(new HuntInput{attack=true,yaw=180});
            // A short hit-stop can fit within one 15 Hz frame. Capture
            // the committed mask without assuming the clock is still frozen.
            for(int n=0;n<hz && rack.hits==0;n++)Tick();
            Expect(((hand.mask^hand.offMask)&2)!=0 && rack.hits==1 && hand.sent,"missing first contact");
            var resumed=JsonUtility.FromJson<FightState>(JsonUtility.ToJson(game.State.fight));
            game.State.fight=resumed;
            hand=resumed.duel[0];
            rack=resumed.enemies[1];
            Pass(1.83f);
            Expect(rack.hits==(weapon==Twins?2:1) && resumed.Valid() && hero.gear.edge[weapon]==100,
                "contact replayed through serialization");
        }

        void Crowd(int hz,int weapon)
        {
            Reset(hz,weapon,1.23f);
            var shell=game.State.fight.enemies[2];
            shell.pos=crab.pos+new Vector3(.16f,0,-1.53f);
            crab.stun=shell.stun=2;
            hero.yaw=180;
            Tick(new HuntInput{attack=true,yaw=180});
            Pass(1.09f);
            int hands=weapon==Twins?2:1;
            Expect(crab.hits==hands && shell.hits==hands && hero.gear.edge[weapon]==100-2*hands,
                $"overlapping volumes {crab.hits}/{shell.hits}");
            Reset(hz,weapon,1.22f);
            crab.hp=1;
            hero.yaw=180;
            int ore=hero.ore;
            Tick(new HuntInput{attack=true,yaw=180});
            Pass(1.1f);
            Expect(crab.hits==1 && hero.ore==ore+1 && hero.gear.edge[weapon]==99,"reward after death");
        }

        internal int Run()
        {
            var original=game.State;
            try
            {
                foreach(int hz in new[]{15,30,60,120,240})
                {
                    foreach(int weapon in new[]{0,Twins,Heavy,Spear})
                    {
                        Practice(hz,weapon);
                        StrikeContinuity(hz,weapon);
                        Crowd(hz,weapon);
                    }
                    for(int w=0;w<Length.Length;w++)
                    {
                        HeldDefense(hz,w);
                        ChangeAndCatch(hz,w);
                        WindInterrupt(hz,w);
                        HoldRune(hz,w);
                    }
                    Stagger(hz);
                    CheckImpact(hz);
                    Interrupt(hz);
                    foreach(int weapon in new[]{Bow,Staff})
                    {
                        Grove(hz,weapon);
                        Broadside(hz,weapon,false);
                        Broadside(hz,weapon,true);
                    }
                }
                foreach(int hz in new[]{24,48,72,96,120,144,240})CheckTiming(hz,hz*5/24);
                foreach(int hz in new[]{60,120,240})
                {
                    CheckTiming(hz,hz*13/60);
                    Missiles(hz,Bow);
                    Missiles(hz,Staff);
                }
                Debug.Log($"STRIKE_CHECKS checks={checks} errors={errors}");
                return errors;
            }
            finally
            {
                game.State=original;
                game.Combat.Prime();
                for(int i=0;i<2;i++)game.Warp(i,original.players[i].pos);
            }
        }
    }
}
