using System;
using System.Collections;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class BayGame
    {
        Hunter Traveler=>hunt.State.players[hunt.Local];
        IEnumerator WalkTo(float x,float z,float y=1.2f,float tolerance=.16f)
        {
            phase="walk to "+new Vector3(x,y,z);
            Vector2 dest=new Vector2(x,z);
            for(int tick=0;tick<205;tick++)
            {
                var d=dest-Traveler.pos.Flat();
                if(d.magnitude<tolerance)break;
                hunt.Driven=new HuntInput {move=d.normalized*Min(1,d.magnitude*5.8f)};
                yield return Wait(1);
            }
            hunt.Driven=default;
            yield return Wait(4);
            Debug.Log($"RUNE_WALK at={Traveler.pos:F2} goal={dest} prompt={hunt.Prompt}");
            if(Vector2.Distance(dest,Traveler.pos.Flat())>tolerance+.12f || Abs(Traveler.pos.y-y)>.49f)
            {
                yield return Still("blocked");
                throw new InvalidOperationException("Walk blocked "+Traveler.pos+" to "+dest+" expected y="+y);
            }
        }

        IEnumerator ActionAt(int stage=-1)
        {
            hunt.Driven=new HuntInput {interact=true};
            yield return Wait(4);
            if(stage>=0)Check(hunt.State.stage==stage,$"Expected story {stage}, got {hunt.State.stage}: {hunt.Prompt}");
        }

        HuntInput BuildAt(int type,int x,int z,int operation=1)
        {
            var order=new WorksInput{kind=type,command=operation,at=new Vector2(x,z)};
            if(operation==2 || operation==3)
            {
                var existing=hunt.State.tide.works.Find(w=>w.type==(Works)type && w.at==order.at);
                Check(existing!=null,"Missing construction target");
                order.target=existing.id;
            }
            return new HuntInput{works=order};
        }

        IEnumerator PlaceAt(int type,int x,int z,int operation=1)
        {
            var s=hunt.State;
            int before=s.tide.revision;
            hunt.Driven=BuildAt(type,x,z,operation);
            yield return Wait(5);
            Debug.Log($"RUNE_BUILD cmd={operation} type={type} at={x},{z} count={s.tide.works.Count} area={hunt.Tides.PoolArea} wood={s.wood} note={Traveler.notice}");
            Check(s.tide.revision>before || operation==5,"Construction failed "+Traveler.notice);
        }

        IEnumerator HuntTrail()
        {
            yield return Still("00-title");
            Tap("hunt");yield return Wait(5);
            Check(hunt!=null,"Title entry");
            hunt.Select(1);yield return Still("01-hunter");
            hunt.Select(0);yield return Still("02-knight");
            bool restore=Has("--hunt-reload");
            hunt.Begin(restore,false,false);
            Check(hunt.Running,"Chapter did not start");
            yield return Wait(15);
            if(restore)
            {
                var s=hunt.State;
                Debug.Log($"RUNE_RESUME stage={s.stage} works={s.tide.works.Count} area={hunt.Tides.PoolArea} wood={s.wood} level={Traveler.level} at={Traveler.pos}");
                Check(s.stage==8 && s.tide.works.Count==3 && hunt.Tides.Sealed && !hunt.Tides.GateOpen &&
                    Traveler.level==2 && s.loot==1 && hunt.Tides.Docked && s.tide.names.Count>0 && s.tide.names[0].title==TideName() && Traveler.fish==4,"Reload failed");
                float expected=float.Parse(File.ReadAllText(Path.Combine(proofDir,"../hunt/held.txt")),System.Globalization.CultureInfo.InvariantCulture);
                Check(Abs(hunt.Tides.PoolLevel-expected)<.008f,"Pool changed on disk");
                yield return Still("20-welcome-back");
                yield return WalkTo(6,16);
                yield return WalkTo(0,14);
                yield return WalkTo(0,4.4f);
                yield return ActionAt();
                yield return WalkTo(0,5.6f,420);
                yield return WalkTo(-4,5.6f,420);
                yield return WalkTo(-4,-5.8f,416);
                yield return WalkTo(0,-5.8f,416);
                yield return Still("21-winch");
                yield return ActionAt(9);
                hunt.CameraYaw=0;
                yield return Still("22-sluice",42);
                yield return Wait(92);
                Check(s.keep.drain>=1 && hunt.Tides.GateOpen,"Winch linkage");
                yield return WalkTo(0,5.52f,416);
                yield return ActionAt(10);
                yield return Still("23-ledger");
                hunt.Save();
                Debug.Log("RUNE_STORY_END ledger and winch OK");
                yield return Homeward();
                yield break;
            }
            TideAudit.Run();
            Debug.Log("RUNE_TIDE_AUDIT OK");
            HuntCombatAudit.Run();
            HuntCombatAudit.Verify(hunt);
            yield return Still("03-port",12);
            yield return ActionAt(1);
            var duel=hunt.State.fight.duel[0];
            var enemy=hunt.State.fight.enemies[0];
            bool special=false,step=false,combo=false;
            for(int n=0;n<450 && !hunt.Combat.Cleared;n++)
            {
                var delta=(enemy.pos-Traveler.pos).Flat();
                float aim=Atan2(delta.x,delta.y)*Rad2Deg;
                var input=new HuntInput{yaw=aim};
                if(delta.magnitude>1.35f)input.move=delta.normalized;
                if(duel.parries>0)hunt.CameraYaw=152;
                if(duel.parries==0)input.block=enemy.wind>0 && enemy.wind<.115f;
                else if(duel.cut==Cut.Idle || duel.cut==Cut.Guard)
                {
                    if(duel.series==1 && !step){input.dodge=true;input.move=Vector2.left;step=true;}
                    else if(duel.series>=3 && !special){input.skill=true;special=true;}
                    else input.attack=true;
                }
                hunt.Driven=input;
                yield return Wait(1);
                if(duel.cut==Cut.Counter && duel.age>.14f && duel.age<.18f)yield return Still("04-parry",1);
                if(duel.cut==Cut.Cast && duel.age>.21f && duel.age<.25f)yield return Still("05-rune",1);
                combo|=duel.combo>=2;
            }
            hunt.Driven=default;
            Debug.Log($"RUNE_COMBAT enemy={enemy.hp} hits={enemy.hits} hp={Traveler.hp} parry={duel.parries} attacks={duel.series} dash={duel.dodges} skill={duel.casts} combo={combo}");
            Check(hunt.Combat.Cleared && duel.parries>0 && duel.casts>0 && duel.dodges>0 && combo,"Combat trial");
            yield return Wait(17);
            yield return WalkTo(1.5f,11.24f);
            yield return ActionAt(3);
            yield return Still("06-receipt");
            yield return WalkTo(-2.05f,12);
            yield return ActionAt();
            Check(hunt.State.loot==1,"Supply chest");
            yield return WalkTo(0,10);
            yield return WalkTo(0,4.4f);
            yield return ActionAt(4);
            yield return Still("07-hall");
            yield return WalkTo(0,2.16f,420);
            yield return ActionAt();
            Check(hunt.State.markOwner==0 && Traveler.notice=="keep.west","Shared chart");
            yield return Still("07-chart");
            hunt.State.markOwner=-1;
            yield return WalkTo(0,5.6f,420);
            yield return WalkTo(-8,5.6f,420);
            yield return WalkTo(-8,3.2f,420);
            yield return ActionAt(5);
            yield return Still("08-supper");
            yield return WalkTo(-8,5.6f,420);
            yield return WalkTo(-10,5.6f,420);
            hunt.CameraYaw=15;
            yield return ActionAt(6);
            yield return Still("09-lift",20);
            yield return WalkTo(-5.8f,5.6f,420);
            yield return ActionAt(7);
            yield return Still("10-engineer");
            hunt.CameraYaw=180;
            yield return WalkTo(8,5.6f,420);
            hunt.Driven=new HuntInput{gear=new GearOrder{action=GearAction.Temper,revision=Traveler.gear.revision}};
            yield return Wait(5);
            Check(Traveler.level==2,"Forge");
            yield return Still("11-forge");
            yield return WalkTo(4,5.6f,420);
            yield return WalkTo(4,-5.8f,424);
            yield return Still("12-gallery");
            yield return WalkTo(-8,-5.8f,424);
            yield return WalkTo(-8,0,424);
            yield return ActionAt();
            Check(Traveler.notice=="keep.archiveBefore","Archive");
            yield return Still("12-archive");
            yield return WalkTo(-8,-5.8f,424);
            yield return WalkTo(8,-5.8f,424);
            hunt.CameraYaw=0;
            yield return WalkTo(8,0,424);
            yield return ActionAt();
            Check(Traveler.notice=="keep.sleep","Bed interaction");
            yield return Still("13-bedroom");
            yield return WalkTo(8,-5.8f,424);
            yield return WalkTo(4,-5.8f,424);
            yield return WalkTo(4,5.6f,420);
            yield return WalkTo(0,5.6f,420);
            yield return WalkTo(0,7.7f,420);
            yield return ActionAt();
            yield return WalkTo(0,14);
            yield return WalkTo(6,16);
            yield return HuntWater();
        }

        IEnumerator Homeward()
        {
            yield return WalkTo(0,-5.8f,416);
            yield return WalkTo(-4,-5.8f,416);
            yield return WalkTo(-4,5.6f,420);
            yield return WalkTo(0,5.6f,420);
            yield return WalkTo(0,7.7f,420);
            yield return ActionAt();
            yield return WalkTo(0,13);
            yield return WalkTo(2.13f,16);
            hunt.Driven=new HuntInput{echo=true};
            yield return Wait(3);
            Check(Traveler.recorded,"Bell recording");
            yield return WalkTo(-2,15);
            hunt.CameraYaw=-94;
            yield return WalkTo(-3.1f,13.8f);
            hunt.Driven=new HuntInput{echo=true};
            yield return Wait(113);
            Check(hunt.State.homeAt>0 && !Traveler.recorded && hunt.State.oreBank==2,"Missing nameplate");
            yield return Still("24-seven");
            yield return WalkTo(-2.04f,16.77f);
            hunt.CameraYaw=3;
            yield return ActionAt();
            Check(hunt.State.wood==73 && Traveler.fish==3,"Ferry trade");
            yield return Still("25-lanterns");
            Check(hunt.Save(),"Save homecoming");
            Debug.Log("RUNE_HOME_OK echo=1 wolf=1 bank=2 wood=73 fish=3");
        }

        string TideName()=>hunt.T("trial.bay");
        IEnumerator HuntWater()
        {
            var water=hunt.Tides;
            var s=hunt.State;
            hunt.ViewBuild=true;
            yield return PlaceAt(0,6,24);
            Check(!water.Sealed,"Gap missing");
            yield return PlaceAt(1,10,24);
            Check(water.Sealed && s.stage==8,"Bay not closed");
            yield return PlaceAt(2,6,20);
            yield return PlaceAt(0,8,21,5);
            hunt.Driven=new HuntInput{works=new WorksInput{command=9,at=new Vector2(8,21),title=TideName()}};
            yield return Wait(3);
            Check(s.tide.names[0].title==TideName(),"Custom harbour name");
            Check(water.Docked && s.tide.names.Count==1,"Mooring or name");
            yield return Still("14-reservoir");
            hunt.ViewBuild=false;
            yield return WalkTo(6,19.6f,.68f);
            yield return WalkTo(6.49f,20.5f,.68f);
            yield return ActionAt();
            Check(Traveler.boat,"Board the skiff");
            yield return PlaceAt(1,10,24,3);
            yield return Wait(38);
            for(int f=0;f<15 && water.Boat.x<9.64f;f++)
            {hunt.Driven=new HuntInput{move=Vector2.right};yield return Wait(1);}
            hunt.Driven=new HuntInput{move=Vector2.up};
            yield return Wait(55);
            hunt.Driven=default;
            Debug.Log($"RUNE_SAIL out={water.Boat}");
            yield return Still("15-outbound");
            Check(water.Boat.y>25,"Did not cross the open gate");
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(3);
            hunt.Driven=new HuntInput{move=Vector2.down};
            for(int f=0;f<111 && water.Boat.y>21.14f;f++)yield return Wait(1);
            hunt.Driven=new HuntInput{jump=true};
            yield return Wait(3);
            Debug.Log($"RUNE_SAIL back={water.Boat} depth={water.BoatDepth:F3} hull={s.tide.hull}");
            Check(water.Boat.y<22.7f,"Return through gate "+water.Boat);
            yield return PlaceAt(1,10,24,3);
            yield return Wait(42);
            Check(water.Sealed,"Gate failed to close");
            yield return ActionAt();
            Check(!Traveler.boat,"Disembark");
            float held=water.PoolLevel;
            hunt.ViewBuild=true;
            for(int n=0;n<1250 && Abs(held-water.Ocean)<.28f;n++)yield return Wait(1);
            Debug.Log($"RUNE_HELD area={water.PoolArea} before={held:F3} held={water.PoolLevel:F3} ocean={water.Ocean:F3} boat={water.Boat}");
            Check(Abs(held-water.PoolLevel)<.045f && Abs(held-water.Ocean)>.25f,"Tide retention");
            yield return Still("16-low-water");
            float before=water.Level(new Vector2(6,21));
            yield return PlaceAt(0,6,24,2);
            yield return Wait(190);
            float after=water.Level(new Vector2(6,21));
            Debug.Log($"RUNE_BREACH sealed={water.Sealed} before={before} after={after}");
            Check(!water.Sealed && Abs(before-after)>.07f,"No flux after breach");
            yield return Still("17-breach");
            yield return PlaceAt(0,6,24);
            Check(water.Sealed,"No recovery");
            yield return Still("18-repair");
            hunt.ViewBuild=false;
            yield return WalkTo(6,20,.68f);
            yield return ActionAt();
            Check(Traveler.fish==2,"Enclosed fishing");
            hunt.Driven=BuildAt(2,6,20,10);
            yield return Wait(3);
            var pier=s.tide.works.Find(w=>w.type==Works.Pier);
            Check(pier.stocked && Traveler.fish==1,"Stock fish");
            yield return Wait(738);
            Check(pier.growth>=1,"Growth");
            yield return ActionAt();
            Check(pier.growth<.03f && Traveler.fish==4,"Harvest");
            Debug.Log($"RUNE_FARM fish={Traveler.fish} stock={pier.stocked}");
            for(int n=0;n<3000 && (water.Ocean<.33f || s.tide.clock<78);n++)yield return Wait(1);
            yield return PlaceAt(1,10,24,3);
            yield return Wait(216);
            yield return PlaceAt(1,10,24,3);
            yield return Wait(45);
            float crest=water.PoolLevel;
            Check(water.Sealed && crest>.25f,"High tide admission");
            for(int n=0;n<1800 && water.Ocean>-.24f;n++)yield return Wait(1);
            Debug.Log($"RUNE_EBB at_close={crest:F3} held={water.PoolLevel:F3} ocean={water.Ocean:F3}");
            Check(water.Ocean<-.23f && Abs(water.PoolLevel-crest)<.045f,"High tide lost");
            hunt.ViewBuild=true;
            yield return Still("19-ebb");
            hunt.ViewBuild=false;
            yield return WalkTo(6,16);
            hunt.Save();
            File.WriteAllText(Path.Combine(proofDir,"held.txt"),water.PoolLevel.ToString("R",System.Globalization.CultureInfo.InvariantCulture));
            Debug.Log("RUNE_HARBOR_OK");
        }
    }
}
