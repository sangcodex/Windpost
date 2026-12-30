using System.Collections;
using UnityEngine;
using static UnityEngine.Mathf;
using static Windpost.HuntMoves;

namespace Windpost
{
    public sealed partial class BayGame
    {
        // Isolated encounter fixtures, using actual character controllers and time-stepped attacks.
        IEnumerator HuntMarsh()
        {
            Tap("hunt");hunt.Select(3,3,0);
            hunt.Begin(false,false,false);
            yield return Wait(14);
            var s=hunt.State;
            var h=Traveler;
            var enemies=s.fight.enemies;
            var d=s.fight.duel[0];
            var field=hunt.World.field;
            var crab=enemies[0];
            s.stage=1;
            h.gear.patterns=63;
            float baseArmor=0;
            for(int j=0;j<=5;j++)
            {
                d.Interrupt();
                h.hp=70;h.weapon=0;
                h.gear.marks[h.weapon]=(Engraving)j;
                crab=enemies[0]=new QuayEnemy(0){recovery=2.5f};
                var next=enemies[5]=new QuayEnemy(5){pos=new Vector3(3,1.2f,10),stun=3};
                float life=next.hp;
                yield return AtCoast(0,11.32f,180);
                hunt.CameraYaw=127;
                var before=crab.pos;
                hunt.Driven=new HuntInput{attack=true,yaw=180};
                for(int n=0;n<16 && crab.hits==0;n++)yield return Wait(1);
                Check(crab.hits==1 && d.mark==(Engraving)j,"Mark did not hit "+j);
                if(j==0)baseArmor=crab.armor;
                if(j==1)Check((crab.pos-before).magnitude>.31f,"Tide knockback");
                if(j==2)Check(crab.burning>1.75f,"Burning");
                if(j==3)Check(next.hp==life-12 && d.arc!=Vector3.zero,"Arc");
                if(j==4)Check(crab.armor<baseArmor-4,"Pierce");
                if(j==5)Check(h.hp==74 && crab.rooted>0,"Healing and root");
                yield return Still("mark-"+j,4);
                if(j==2)
                {
                    float old=crab.hp;
                    yield return Wait(21);
                    Check(crab.hp<old-2,"Persistent flames");
                }
                Debug.Log($"RUNE_MARK mark={j} hp={crab.hp} armor={crab.armor} push={(crab.pos-before).magnitude:F2} secondary={next.hp} aid={h.hp}");
            }
            h.gear.marks[0]=Engraving.Plain;
            enemies[5]=new QuayEnemy(5);
            enemies[0]=new QuayEnemy(0);
            d.Interrupt();
            h.hp=100;
            h.weapon=0;
            var boar=enemies[3]=new QuayEnemy(3){yaw=180,stun=5};
            yield return AtCoast(-15,-13.97f,180);
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            yield return Wait(12);
            Check(d.wallCue && d.effect==Impact.Stone && d.point.z< -15 &&
                !s.salvage.Gone(Repair.Breaker),"Light blade vs stone "+d.effect+" "+d.point);
            yield return Wait(22);
            d.Interrupt();
            h.hp=100;
            h.weapon=Spear;
            boar=enemies[3]=new QuayEnemy(3){yaw=180};
            yield return AtCoast(-15,-13.8f,0);
            while(boar.wind>.035f)yield return Wait(1);
            hunt.Driven=new HuntInput{attack=true,yaw=0};
            yield return Wait(10);
            Debug.Log($"RUNE_SPEAR hp={h.hp} wind={boar.wind} rush={boar.rush} stun={boar.stun} contact={d.effect} point={d.point}");
            Check(boar.stun>0 && boar.rush==0 && d.effect==Impact.Intercept && h.hp>=99,"Spear intercept");
            yield return Still("07-brace",2);
            yield return Wait(15);
            d.Interrupt();
            boar=enemies[3]=new QuayEnemy(3){yaw=0,pos=field.Place(new Vector2(-13.59f,-12.53f))};
            yield return AtCoast(-13.59f,-8.93f,180);
            while(boar.wind>.31f)yield return Wait(1);
            hunt.Driven=new HuntInput{dodge=true,yaw=180,move=Vector2.left};
            yield return Wait(1);hunt.Driven=default;
            yield return Wait(25);
            Check(s.salvage.Gone(Repair.Barricade),"Breakaway rail "+boar.pos);
            yield return Still("08-rail");
            boar.stun=6;
            boar.pos=field.Place(new Vector2(-16,-12));
            yield return AtCoast(-13.61f,-9.68f,0);
            int balance=s.wood;
            yield return ActionAt();
            yield return ActionAt();
            Check(!s.salvage.Gone(Repair.Barricade) && s.wood==balance-2 && s.salvage.repaired==1,
                "Barricade repaired once "+h.notice);
            h.weapon=Heavy;
            d.Interrupt();
            yield return AtCoast(-15,-13.97f,180);
            hunt.Driven=new HuntInput{attack=true,yaw=180};
            yield return Wait(22);
            Check(s.salvage.Gone(Repair.Breaker),"Heavy sword through ruin "+d.point);
            var weaver=enemies[4]=new QuayEnemy(4){pos=field.Place(new Vector2(14,-12)),yaw=31};
            yield return AtCoast(15.73f,-9.34f,210);
            for(int n=0;n<57 && d.silk<=0;n++)yield return Wait(1);
            Check(weaver.entangle>0 && d.silk>0,"Silk trap "+weaver.pos+" wind "+weaver.wind);
            yield return Still("09-snared",4);
            hunt.Driven=new HuntInput{dodge=true,move=Vector2.right};
            yield return Wait(2);hunt.Driven=default;
            Check(d.silk==0 && d.immunity>0,"Dodge to release");
            yield return Wait(19);
            s.stage=4;
            hunt.Warp(0,new Vector3(8,420.08f,5.58f));
            yield return Wait(11);
            hunt.Driven=new HuntInput{echo=true};
            yield return Wait(3);
            Check(h.recorded && h.voice==Voice.Anvil,"Smith echo");
            yield return AtCoast(0,11.98f,180);
            hunt.Driven=new HuntInput{echo=true};
            yield return Wait(2);
            Check(enemies[0].armor<=5 && enemies[0].stun>0 && !h.recorded,"Sonic armor");
            yield return Still("10-resonance",4);
            h.weapon=Twins;
            d.Interrupt();
            var jelly=enemies[5]=new QuayEnemy(5);
            yield return AtCoast(-17.53f,3.54f,-90);
            float force=0;
            for(int n=0;n<180 && jelly.hp>0;n++)
            {
                var delta=jelly.pos-h.pos;
                float yaw=Atan2(delta.x,delta.z)*Rad2Deg;
                hunt.Driven=new HuntInput{attack=n%9==0,move=delta.magnitude>.97f?delta.Flat().normalized:default,yaw=yaw};
                if(n==7)yield return Still("11-sprout",1);
                else yield return Wait(1);
                force+=d.damage;
            }
            hunt.Driven=default;
            Check(jelly.hp==0 && jelly.rebirth>0 && force>0,"Twin blades did not reach small enemy");
            Check(hunt.Save() && s.Valid(),"Encounter persistence");
            Debug.Log($"RUNE_MARSH_OK marks=5 intercept=1 barrier={s.salvage.repaired} web=1 smith=1 twin_hits={jelly.hits}");
        }
    }
}
