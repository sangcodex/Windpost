using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;
using static Windpost.NightWatch;

namespace Windpost
{
    sealed partial class HuntThreatChecks
    {
        readonly HuntGame game;
        readonly HuntInput[] input=new HuntInput[2];
        HuntState state;
        NightWatch watch;
        Hunter hero;
        QuayEnemy e;
        Duel d;
        int hz,id,errors,checks;
        float dt;

        public HuntThreatChecks(HuntGame g)=>game=g;

        void Expect(bool pass,string note)
        {
            checks++;
            if(pass)return;
            errors++;
            Debug.LogWarning($"THREAT_MISS hz={hz} k={id} {note}");
        }

        void Tick(HuntInput command=default)
        {
            input[0]=command;
            state.time+=dt;
            game.Combat.Step(dt,input);
        }

        void Pass(float seconds,HuntInput command=default)
        {
            for(int j=0;j<RoundToInt(seconds*hz);j++)Tick(command);
        }

        Vector3 FloorAt(float x,float z)=>game.World.field.Place(new Vector2(x,z));

        void Ready(int rate,int k,int tool=0,float gap=1.22f,float side=1)
        {
            hz=rate;
            id=k;
            dt=1f/rate;
            state=game.State=new HuntState{stage=7};
            state.wardrobe.Discover(7);
            state.fight.enemies[0].hp=0;
            watch=state.fight.watch;
            watch.open=true;
            watch.keepers=1;
            watch.lead=k-First;
            e=state.fight.enemies[k];
            e.hp=Foes[k].life;
            e.pos=FloorAt(-7,-21);
            e.yaw=side>0?0:180;
            d=state.fight.duel[0];
            hero=state.players[0];
            hero.weapon=tool;hero.ground=true;
            hero.yaw=side>0?180:0;
            game.Warp(0,FloorAt(-7,-21+side*gap));
            input[0]=input[1]=default;
        }

        void Archive()
        {
            var legacy=new FightState();
            System.Array.Resize(ref legacy.enemies,First);
            legacy.watch=null;
            legacy.enemies[4].hp=72;
            legacy.duel[0].mask=63;
            legacy.duel[1].lasso=1.28f;
            legacy.duel[1].catchId=6;
            legacy.bolts[2].time=.7f;
            legacy.bolts[2].owner=1;
            var next=JsonUtility.FromJson<FightState>(JsonUtility.ToJson(legacy));
            int before=JsonUtility.ToJson(next).Length;
            var spider=next.enemies[4];
            Expect(next.UpgradeQuay() && next.Valid(),"upgrade seven");
            var current=next.enemies;
            Expect(next.UpgradeQuay() && next.enemies==current && spider==current[4] && current[4].hp==72 &&
                current[7].hp==0 && current[8].hp==0 && current[9].hp==0 &&
                next.duel[1].catchId==6 && next.duel[0].mask==63 && next.bolts[2].time==.7f,"archive lineage");
            Debug.Log($"THREAT_ARCHIVE old={before} expanded={JsonUtility.ToJson(next).Length}");
            legacy.duel[1].catchId=7;
            Expect(!legacy.UpgradeQuay() && legacy.enemies.Length==7,"foreign catch");
            next.watch.keepers=8;
            Expect(!next.Valid(),"keeper corruption");
            next.watch.keepers=0;
            next.watch.stamps[1].beats=3;
            Expect(!next.Valid(),"invalid rhythm");
            System.Array.Resize(ref legacy.enemies,6);
            Expect(!legacy.UpgradeQuay(),"partial roster");
        }

        void Contact(int rate,int k,bool bare=false)
        {
            for(int side=-1;side<=1;side+=2)
            {
                int hits=0;
                for(int tool=0;tool<6;tool++)
                {
                    Ready(rate,k,tool,tool==Twins?1.07f:Missile(tool)?2.77f:1.26f,side);
                    e.rooted=1.12f;
                    if(bare)e.armor=0;
                    Tick(new HuntInput{attack=true,yaw=hero.yaw});
                    Pass(.87f,new HuntInput{yaw=hero.yaw});
                    if(e.hits>0)hits|=1<<tool;
                    Expect(e.hits>0 && state.fight.Valid(),$"slope={side} bare={bare} tool={tool} enemy={e.pos} player={hero.pos}");
                }
                Debug.Log($"THREAT_REACH hz={hz} k={id} side={side} bare={bare} mask={hits}");
            }
        }

        void Response(int rate,int k,int response)
        {
            Ready(rate,k,0,k==8?1.04f:k==9?1.93f:1.26f);
            Tick();
            Expect(e.wind>0,"warning missing");
            bool send=false;
            for(int i=0;i<rate*2;i++)
            {
                float t=e.rush;
                bool parry=response==2 && t>0 && t<WatchPose.Span(k)*.79f;
                bool dodge=response==3 && t>0;
                Tick(new HuntInput{yaw=180,block=response==1 || parry,dodge=dodge && !send,move=dodge?Vector2.right:default});
                if(dodge)send=true;
                if(e.collisions!=0 || e.stun>0 || e.recovery>0)break;
            }
            bool safe=response>=2;
            float expected=safe?100:100-Foes[k].power*.82f*(response==1?.21f:1);
            Expect(Abs(hero.hp-expected)<.1f && (response!=2 || d.parries==1),
                $"response={response} hp={hero.hp}/{expected} parry={d.parries} rush={e.rush} hit={e.collisions} full={d.cut}");
            Pass(.32f);
            Expect(Abs(hero.hp-expected)<.1f && e.collisions<=1,$"repeated strike response={response}");
        }

        internal int Run()
        {
            var original=game.State;
            try
            {
                Archive();
                BeyondCoast();
                Boundary();
                Path();
                for(int k=First;k<=Last;k++)Signals(k);
                Tide();
                Strides();
                Record();
                Exchange();
                Timing();
                foreach(int rate in new[]{15,30,60,144,240})
                for(int k=First;k<=Last;k++)
                {
                    Contact(rate,k);
                    if(k!=9)Contact(rate,k,true);
                    for(int response=0;response<4;response++)Response(rate,k,response);
                    ReplyToEcho(rate,k);
                }
                Debug.Log($"THREAT_CHECKS cases={checks} errors={errors}");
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
