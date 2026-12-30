using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    // Exercise the actual sweep, player controller and enemy rules at a range
    // of simulation rates, without changing the production voyage.
    sealed class TempoProof
    {
        readonly HuntGame game;
        readonly HuntInput[] frame=new HuntInput[2];
        HuntState s;
        Duel d;
        QuayEnemy rack;
        Hunter h;
        int checks,hz;
        float dt;

        internal TempoProof(HuntGame game)=>this.game=game;

        void Assert(bool value,string label)
        {
            checks++;
            if(!value)throw new InvalidOperationException($"Tempo {label} fps={hz} w={h.weapon} cut={d.cut} age={d.age:F3} hits={rack.hits} series={d.series} pos={h.pos:F3}");
        }

        void Reset(int w=0,float gap=1.26f)
        {
            s=game.State=new HuntState();
            d=s.fight.duel[0];h=s.players[0];rack=s.fight.enemies[1];
            frame[0]=frame[1]=default;
            h.weapon=w;
            h.ground=true;
            game.Warp(0,rack.pos+Vector3.forward*gap);
        }

        void Tick(HuntInput input=default,HuntInput mate=default)
        {
            input.yaw=180;
            frame[0]=input;frame[1]=mate;
            game.Combat.Step(dt,frame);
        }

        void RunFor(float duration,HuntInput input=default)
        {
            for(int n=0;n<RoundToInt(duration*hz);n++)Tick(input);
        }

        void TapAndHold()
        {
            for(int w=0;w<Length.Length;w++)
            {
                Reset(w,Missile(w)?3.49f:1.14f);
                Tick(new HuntInput{attack=true,held=true});
                RunFor(.098f,new HuntInput{held=true});
                Tick(new HuntInput{release=true});
                RunFor(.93f);
                int expected=w==Twins?2:1;
                Assert(d.cut==Cut.Idle && d.series==1 && rack.hits==expected && d.charge==0,"tap");
                Assert(h.gear.edge[w]==100 && d.trainingHits==expected,"training");
                Reset(w,Missile(w)?3.49f:1.14f);
                Tick(new HuntInput{attack=true,held=true});
                RunFor(1.32f,new HuntInput{held=true});
                Assert(d.cut==Cut.Draw && d.charge==1 && rack.hits==0,"wind");
                Tick(new HuntInput{release=true});
                RunFor(1.13f);
                Assert(d.cut==Cut.Idle && d.series==1 && rack.hits==expected,"release");
                Assert(s.Valid(),"validity");
            }
        }

        void Chain()
        {
            Reset(0,1.6f);
            Tick(new HuntInput{attack=true});
            for(int n=1;n<=4;n++)
            {
                for(int j=0;j<hz && !d.sent;j++)Tick();
                Assert(d.sent && d.series==n && d.combo==n,"sequence "+n);
                if(n==4){Assert(d.cut==Cut.Turn,"turn");break;}
                var span=Timing(d.cut,0);
                while(d.age<span.end-.038f && d.cut!=Cut.Idle)Tick();
                for(int j=0;j<2;j++)Tick(new HuntInput{attack=true});
                for(int j=0;j<hz && d.series==n;j++)Tick();
            }
            RunFor(1.3f);
            Assert(d.series==4 && d.cut==Cut.Idle && rack.hits==4,"one intent");
            Reset(Heavy);
            Tick(new HuntInput{attack=true});
            Tick(new HuntInput{attack=true});
            RunFor(1.2f);
            Assert(d.series==1 && d.queued==Intent.None,"expiry");
            Reset();
            Tick(new HuntInput{attack=true});
            RunFor(.135f);
            Tick(new HuntInput{dodge=true,move=Vector2.left});
            Tick(new HuntInput{attack=true});
            for(int j=0;j<CeilToInt(.28f*hz) && d.dodges==0;j++)Tick();
            RunFor(.058f);
            Assert(d.dodges==1 && h.pos.x<rack.pos.x && d.cut==Cut.Step,"dodge buffered");
            Tick(new HuntInput{attack=true});
            for(int j=0;j<hz && d.series<2;j++)Tick();
            Assert(d.cut==Cut.Return,"return");
            Reset(0,2.33f);
            Tick(new HuntInput{attack=true,sprint=true,move=Vector2.down});
            Assert(d.cut==Cut.Rush,"rush");
            RunFor(.85f);
            Assert(rack.hits==1,"rush contact");
        }

        void Defense()
        {
            Reset();
            Tick(new HuntInput{guardTap=true});
            Assert(d.cut==Cut.Guard && d.guard>0,"one frame guard");
            RunFor(.45f,new HuntInput{block=true});
            Assert(d.guard==0 && d.cut==Cut.Guard,"held block does not refresh");
            Reset();
            Tick(new HuntInput{attack=true,held=true});
            RunFor(.35f,new HuntInput{held=true});
            Tick(new HuntInput{switchWeapon=true,held=true});
            RunFor(.64f);
            Assert(h.weapon==1 && d.cut==Cut.Idle && rack.hits==0,"switch during draw");
            Reset();
            Tick(new HuntInput{attack=true});
            Tick(new HuntInput{block=true});
            RunFor(.34f,new HuntInput{block=true});
            Assert(d.cut==Cut.Guard && rack.hits==1,"guard after swing");
            Reset();
            Tick(new HuntInput{attack=true});
            Tick(new HuntInput{attack=true});
            h.swimming=true;Tick();h.swimming=false;
            RunFor(.66f);
            Assert(d.queued==Intent.None && d.cut==Cut.Idle,"swim cancelled pending");
        }

        void Shared()
        {
            Reset();
            var other=s.players[1]=Hunter.Start(1,1);
            s.guestKnown=true;
            game.Warp(1,new Vector3(3,1.2f,11.74f));
            var traveler=s.fight.duel[1];
            traveler.cut=Cut.Guard;traveler.age=.25f;
            bool found=false;
            for(int n=0;n<2*hz;n++)
            {
                float a=traveler.age;
                Tick(new HuntInput{attack=n==0},new HuntInput{block=true});
                if(d.stop>0)
                {
                    Assert(traveler.stop==0 && Abs(traveler.age-a-dt)<.001f,"local clock");
                    found=true;
                }
            }
            if(hz>30)Assert(found,"missed stop");
            Reset();
            for(int n=0;n<hz;n++)
            {
                Tick(new HuntInput{attack=n==0,suspension=2});
                Assert(d.stop==0,"stop disabled");
            }
            Assert(rack.hits==1,"contact without stop");
            Reset();
            var enemy=s.fight.enemies[0];
            game.Warp(0,enemy.pos+Vector3.forward*1.21f);
            s.guestKnown=true;
            s.players[1]=Hunter.Start(0,1);s.players[1].ground=true;
            game.Warp(1,enemy.pos+new Vector3(.49f,0,1.19f));
            enemy.armor=0;enemy.exposed=enemy.stun=1.4f;
            enemy.hp=42;
            var end=new HuntInput{execute=true,yaw=180};
            Tick(end,end);
            RunFor(1);
            Assert(enemy.hp==0 && enemy.hits==1 && h.ore+s.players[1].ore==5,"one finish reward");
            Assert(s.Valid(),"finisher state");
            Reset();
            var crab=s.fight.enemies[0];
            crab.pos=rack.pos;
            crab.stun=2;
            Tick(new HuntInput{attack=true});
            RunFor(1);
            Assert(crab.hits==1 && rack.hits==1 && d.contacts>=2,"multi target");
        }

        public void Run()
        {
            var original=game.State;
            try
            {
                foreach(int rate in new[]{15,30,60,120,240})
                {
                    hz=rate;dt=1f/hz;
                    TapAndHold();
                    Chain();
                    Defense();
                    Shared();
                    Debug.Log($"TEMPO_RATE fps={rate} checks={checks}");
                }
                Debug.Log($"HUNT_TEMPO cases={checks} rates=5");
            }
            finally
            {
                game.State=original;
                game.Combat.Prime();
                for(int j=0;j<2;j++)game.Warp(j,original.players[j].pos);
            }
        }
    }
}
