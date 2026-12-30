using System;
using UnityEngine;
using static Windpost.HuntMoves;

namespace Windpost
{
    // Only invoked by the isolated in-player proof.
    public static class HuntCombatAudit
    {
        static void Expect(bool ok,string why)
        {
            if(!ok)throw new InvalidOperationException("Combat audit: "+why);
        }

        public static void Run()
        {
            int count=0;
            for(int w=0;w<Length.Length;w++)
            for(Cut cut=Cut.Slash;cut<=Cut.Cast;cut++)
            {
                var timing=Timing(cut,w);
                Expect(timing.Cross(0,timing.total) && !timing.Cross(timing.end,timing.total) &&
                       !timing.Cross(0,timing.start-.0001f),"open and close "+cut);
                foreach(int hz in new[]{12,30,60,144,240})
                {
                    float sum=0;
                    for(int j=0;j<hz*timing.total;j++)
                    {
                        float a=j/(float)hz,b=(j+1)/(float)hz;
                        if(timing.Cross(a,b))sum+=timing.Flow(b)-timing.Flow(a);
                    }
                    Expect(Mathf.Abs(sum-1)<.001f,"skipped sweep "+w+" "+cut+" at "+hz);
                    count++;
                }
                for(int j=0;j<=32;j++)
                {
                    Blade(cut,w,j/32f,out var hand,out var tip);
                    Expect(Mathf.Abs(Vector3.Distance(hand,tip)-Length[w])<.001f,"weapon length");
                }
            }
            Expect(HuntCombat.InCone(Vector3.forward,Vector3.forward,1.5f) &&
                   !HuntCombat.InCone(Vector3.back,Vector3.forward,2),"guard cone");
            Expect(HuntCombat.Separation(Vector3.back,Vector3.forward,Vector3.zero,out var closest)==0 &&
                   closest==Vector3.zero,"missile swept segment");
            var state=new FightState();
            var copy=JsonUtility.FromJson<FightState>(JsonUtility.ToJson(state));
            Expect(copy.Valid() && copy.enemies[0].hp==state.enemies[0].hp,"state roundtrip");
            copy.duel[1].catchId=copy.enemies.Length;
            Expect(!copy.Valid(),"malformed target rejected");
            Debug.Log("HUNT_COMBAT_TIMING cases="+count+" OK");
        }

        // Exercise the original quay colliders and the current tide, without editing the town.
        static void SurfaceProof(HuntGame game)
        {
            const float dt=1f/60;
            var input=new HuntInput[2];
            Dart Strike(Vector3 pos,float yaw,int weapon,Impact expected)
            {
                var state=game.State=new HuntState();
                var hero=state.players[0];
                hero.ground=true;
                hero.weapon=weapon;
                hero.yaw=yaw;
                game.Warp(0,pos);
                var d=state.fight.duel[0];
                input[0]=new HuntInput{attack=true,yaw=yaw};
                for(int frame=0;frame<45 && d.contacts==0;frame++)
                {
                    game.Combat.Step(dt,input);
                    input[0].attack=false;
                }
                Expect(d.contacts==1 && d.effect==expected && d.damage==0,
                       "surface "+expected+" at "+pos+" got "+d.contacts+" "+d.effect+" aim "+d.aim);
                return state.fight.bolts[0];
            }
            var wood=Strike(new Vector3(-3.71f,1.21f,15),-90,Bow,Impact.Splinter);
            Expect(wood.stuck>0 && !wood.bouncing && wood.time==0,"arrow lodged in cherry");
            var stone=Strike(new Vector3(-6.2f,1.21f,9.4f),180,Bow,Impact.Stone);
            Expect(stone.bouncing && stone.velocity.z>0 && stone.damage==0,"spent arrow reflected off well");
            for(int j=0;j<36;j++)game.Combat.Step(dt,input);
            Expect(stone.stuck>0 && stone.time==0,"spent arrow settled");

            var field=game.World.field;
            foreach(var kind in new[]{Impact.Sand,Impact.Water})
            {
                bool found=false;
                for(int n=0;n<90;n++)
                {
                    var p=new Vector2(8,17+n*.033f);
                    float bed=field.Ground(p),depth=game.Tides.Level(p)-bed;
                    if(kind==Impact.Sand ? bed>.8f || depth>0 || field.OnPath(p) || field.OnBridge(p)
                                         : depth<.12f || depth>.85f)continue;
                    Strike(p.Up(bed+.04f),90,0,kind);
                    for(int j=0;j<22;j++)game.Combat.Step(dt,input);
                    var last=game.State.fight.duel[0];
                    Expect(last.contacts==1,"one foot plant on "+kind+" observed "+last.contacts+" "+last.effect+" "+last.point);
                    found=true;
                    break;
                }
                Expect(found,"missing beach sample "+kind);
            }
            Debug.Log("HUNT_COMBAT_SHORE cherry=1 well=1 settled=1 sand=1 water=1 OK");
        }

        public static void Verify(HuntGame game)
        {
            Expect(game.Host && game.Running,"requires in-player host");
            var original=game.State;
            float clock=Time.timeScale;
            int hits=0;
            var input=new HuntInput[2];
            try
            {
                foreach(int hz in new[]{15,30,120})
                for(int w=0;w<Length.Length;w++)
                {
                    var state=game.State=new HuntState();
                    var h=state.players[0];
                    h.ground=true;
                    h.weapon=w;
                    var rack=state.fight.enemies[1];
                    game.Warp(0,rack.pos+Vector3.forward*(Missile(w)?3.7f:1.038f));
                    input[0]=new HuntInput {attack=true,yaw=180};
                    for(int frame=0;frame<hz;frame++)
                    {
                        game.Combat.Step(1f/hz,input);
                        input[0].attack=false;
                    }
                    Expect(rack.hits==(w==Twins?2:1),"training weapon="+w+" fps="+hz+" hits="+rack.hits);
                    if(w==Twins)Expect((state.fight.duel[0].mask&state.fight.duel[0].offMask&2)!=0,
                        "each hooked blade must connect once");
                    hits+=rack.hits;
                    Expect(state.fight.Valid(),"training state");
                }
                var duel=game.State=new HuntState();
                var player=duel.players[0];
                player.ground=true;
                game.Warp(0,new Vector3(0,1.2f,11.45f));
                var enemy=duel.fight.enemies[0];
                var move=duel.fight.duel[0];
                const float dt=1f/60;
                for(int frame=0;frame<100 && move.parries==0;frame++)
                {
                    input[0]=new HuntInput {block=enemy.wind>0 && enemy.wind<.103f};
                    game.Combat.Step(dt,input);
                }
                Expect(move.parries==1 && player.hp==100 && move.grace>0,"precise guard");
                input[0]=new HuntInput {attack=true};
                game.Combat.Step(dt,input);
                input[0]=default;
                for(int j=0;j<5 && move.cut!=Cut.Counter;j++)game.Combat.Step(dt,input);
                Expect(move.cut==Cut.Counter,"queued riposte start");
                for(int j=0;j<31;j++)game.Combat.Step(dt,input);
                Expect(enemy.hits==1 && enemy.armor<=0 && enemy.hp>0,"one hit and armor broken");
                SurfaceProof(game);
                Expect(Time.timeScale==clock,"global clock changed");
                Debug.Log("HUNT_COMBAT_PLAYER rack="+hits+" parry="+move.parries+" counter="+enemy.hits+" OK");
            }
            finally
            {
                game.State=original;
                for(int i=0;i<original.players.Length;i++)game.Warp(i,original.players[i].pos);
            }
        }
    }
}
